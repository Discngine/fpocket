"""Issue #213: the -P residue list was parsed incorrectly."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

# Residues of 1UYD (chain A) within 5 A of the ligand PU8.
SITE = [22, 48, 51, 52, 55, 93, 96, 97, 98, 103, 107, 108, 111, 135, 136, 138,
        139, 150, 162, 184, 186]


def spec(residues, insertion):
    return ".".join("%d:%s:A" % (r, insertion) for r in residues)


def run(tmp_path, pdb_name, *args):
    return subprocess.run([FPOCKET, "-f", pdb_name, *args], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


def alpha_spheres(tmp_path, code):
    """Number of alpha spheres of each pocket, from <code>_info.txt."""
    counts = []
    with open(os.path.join(str(tmp_path), code + "_out", code + "_info.txt")) as f:
        for line in f:
            if "Number of Alpha Spheres" in line:
                counts.append(int(line.split(":")[1]))
    return counts


def explicit_pocket(tmp_path, pdb_name, residue_spec):
    code = os.path.splitext(pdb_name)[0]
    # no stale result of a previous run
    shutil.rmtree(os.path.join(str(tmp_path), code + "_out"), ignore_errors=True)
    result = run(tmp_path, pdb_name, "-u", "2", "-P", residue_spec)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"No pocket" not in result.stderr
    return alpha_spheres(tmp_path, code)


def test_empty_insertion_code_is_the_same_as_dash(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    with_dash = explicit_pocket(tmp_path, "1UYD.pdb", spec(SITE, "-"))
    assert len(with_dash) == 1 and with_dash[0] > 30
    # the documented form 127::A.128::A
    assert explicit_pocket(tmp_path, "1UYD.pdb", spec(SITE, "")) == with_dash


def test_negative_residue_numbers(tmp_path):
    """Renumber 1UYD so that part of the site has negative residue numbers:
    the same pocket must be found."""
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    expected = explicit_pocket(tmp_path, "1UYD.pdb", spec(SITE, ""))
    shift = -100
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as src, \
            open(os.path.join(str(tmp_path), "shifted.pdb"), "w") as dst:
        for line in src:
            if line.startswith(("ATOM", "HETATM", "TER", "ANISOU")) and line[22:26].strip():
                line = line[:22] + "%4d" % (int(line[22:26]) + shift) + line[26:]
            dst.write(line)
    shifted = [r + shift for r in SITE]
    assert min(shifted) < 0 < max(shifted)
    assert explicit_pocket(tmp_path, "shifted.pdb", spec(shifted, "")) == expected


@pytest.mark.parametrize("bad", ["138:A", "abc::A", "138::", "138:AB:A", "138::A:B",
                                 ".", "138::A.x", "13x::A"])
def test_malformed_pocket_is_an_error(tmp_path, bad):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = run(tmp_path, "1UYD.pdb", "-P", bad)
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"! Invalid pocket specification" in result.stderr
    assert not (tmp_path / "1UYD_out").exists()
