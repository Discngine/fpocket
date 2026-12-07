"""Issue #242: dpocket only understood `-f X [-o Y]` in that order, because
fpocket's getopt_long permuted the command line before dpocket read it, and
-e/-E reset the -d distance."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DPOCKET = os.path.join(REPO, "bin", "dpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def dpocket(tmp_path, *args):
    """Run dpocket on 1UYD/PU8 and return the output rows as {column: value}
    for the explicit pocket, plus the number of fpocket pockets found."""
    if not (tmp_path / "1UYD.pdb").exists():
        shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
        (tmp_path / "one.txt").write_text("1UYD.pdb\tPU8\n")
    result = subprocess.run([DPOCKET, *args], cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    return result


def explicit_row(path):
    header, row = [line.split() for line in open(path).read().splitlines()[:2]]
    return dict(zip(header, row))


def n_rows(path):
    return len(open(path).read().splitlines()) - 1


def test_options_in_any_order(tmp_path):
    dpocket(tmp_path, "-f", "one.txt")
    default = explicit_row(tmp_path / "dpout_explicitp.txt")

    orders = {
        "a": ["-f", "one.txt", "-d", "6.0", "-o", "a"],
        "b": ["-f", "one.txt", "-o", "b", "-d", "6.0"],
        "c": ["-o", "c", "-d", "6.0", "-f", "one.txt"],
        "d": ["-d", "6.0", "-e", "-o", "d", "-f", "one.txt"],   # -e must not reset -d
    }
    for prefix, args in orders.items():
        result = dpocket(tmp_path, *args)
        assert b"Invalid value" not in result.stdout and b"No input file" not in result.stdout
        row = explicit_row(tmp_path / (prefix + "_exp.txt"))
        # a larger interface distance selects more alpha spheres
        assert int(row["nb_AS"]) > int(default["nb_AS"]), args
        assert row["nb_AS"] == explicit_row(tmp_path / "a_exp.txt")["nb_AS"], args
    assert not [f for f in os.listdir(tmp_path) if f.startswith("-")]


def test_output_prefix_before_input(tmp_path):
    dpocket(tmp_path, "-o", "base", "-f", "one.txt")
    for suffix in ("_exp.txt", "_fp.txt", "_fpn.txt"):
        assert n_rows(tmp_path / ("base" + suffix)) >= 1


def test_second_interface_definition_keeps_distance(tmp_path):
    dpocket(tmp_path, "-o", "e4", "-f", "one.txt", "-E")
    dpocket(tmp_path, "-o", "e6", "-f", "one.txt", "-d", "6.0", "-E")
    dpocket(tmp_path, "-E", "-d", "6.0", "-o", "e6b", "-f", "one.txt")
    e4, e6, e6b = (explicit_row(tmp_path / (p + "_exp.txt")) for p in ("e4", "e6", "e6b"))
    assert e4["n_abpa"] != e6["n_abpa"] or e4["hydrophobicity_score"] != e6["hydrophobicity_score"]
    assert e6["hydrophobicity_score"] == e6b["hydrophobicity_score"]


@pytest.mark.parametrize("args", [
    ["-o", "g", "-m", "3.6", "-f", "one.txt", "-M", "5.0"],
    ["-m", "3.6", "-M", "5.0", "-f", "one.txt", "-o", "g"],
])
def test_fpocket_options_still_reach_fpocket(tmp_path, args):
    dpocket(tmp_path, "-f", "one.txt")
    dpocket(tmp_path, *args)
    default = n_rows(tmp_path / "dpout_fpocketp.txt") + n_rows(tmp_path / "dpout_fpocketnp.txt")
    restricted = n_rows(tmp_path / "g_fp.txt") + n_rows(tmp_path / "g_fpn.txt")
    assert 1 <= restricted < default
