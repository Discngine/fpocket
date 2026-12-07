"""Issue #244: tpocket statistics (stale neighbour count in REL_OVLP3, failed
sets in the mean ligand volume), the unused -d distance and the collision of
tpocket's -k with fpocket's -k <chains>.

The fourth defect of the issue (the mean relative overlap of criterion 6 read
the column of criterion 5) is not covered: no sample structure gives different
values for the two columns."""
import os
import re
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPOCKET = os.path.join(REPO, "bin", "tpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def tpocket(tmp_path, rows, *args):
    """Run tpocket on rows of (apo, holo, ligand); return the rows of the
    per-set statistics as {column: value} and the text of the global file."""
    if not (tmp_path / "1UYD.pdb").exists():
        shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    (tmp_path / "list.txt").write_text("".join("\t".join(r) + "\n" for r in rows))
    result = subprocess.run([TPOCKET, *args], cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    lines = [line.split() for line in open(tmp_path / "stats_p.txt").read().splitlines()]
    return [dict(zip(lines[0], row)) for row in lines[1:]], open(tmp_path / "stats_g.txt").read()


GOOD = ("1UYD.pdb", "1UYD.pdb", "PU8")
FAILED = ("1UYD.pdb", "1UYD.pdb", "XXX")   # no such ligand: the set fails


def test_rel_ovlp3_uses_the_atoms_of_its_own_pocket(tmp_path):
    (row,), general = tpocket(tmp_path, [GOOD], "-L", "list.txt")
    # 1UYD against itself: the three criteria select pocket 1, so the relative
    # overlap of criterion 3 is the one of criterion 2 (it was 0.00, computed
    # with the atom count of the previous pocket).
    assert row["POS1"] == row["POS2"] == row["POS3"] == "1"
    assert float(row["REL_OVLP3"]) > 0
    assert row["REL_OVLP3"] == row["REL_OVLP2"]
    distance_section = general.split("1st overlap criteria")[0]
    mean = re.search(r"Mean relative overlap\s*:\s*([-\d.]+)", distance_section).group(1)
    assert float(mean) == pytest.approx(float(row["REL_OVLP3"]), abs=0.01)


def test_mean_ligand_volume_ignores_failed_sets(tmp_path):
    rows, general = tpocket(tmp_path, [GOOD, FAILED], "-L", "list.txt")
    assert rows[1]["NB_PCK"] == "-1"
    mean = float(re.search(r"Mean ligand volume \(estimation\)\s*:\s*([-\d.]+)", general).group(1))
    assert mean == pytest.approx(float(rows[0]["LIGVOL"]), abs=0.01)


def test_d_sets_the_distance_defining_the_actual_pocket(tmp_path):
    (default,), _ = tpocket(tmp_path, [GOOD], "-L", "list.txt")
    (wide,), _ = tpocket(tmp_path, [GOOD], "-L", "list.txt", "-d", "6.0")
    (wide_first,), _ = tpocket(tmp_path, [GOOD], "-d", "6.0", "-L", "list.txt")
    # a larger actual pocket: the same predicted pocket covers less of it
    assert float(wide["REL_OVLP2"]) < float(default["REL_OVLP2"])
    assert wide["REL_OVLP2"] == wide_first["REL_OVLP2"]
    # fpocket itself is not affected
    assert wide["NB_PCK"] == default["NB_PCK"]


def test_k_keeps_the_fpocket_output_and_all_chains(tmp_path):
    (default,), _ = tpocket(tmp_path, [GOOD], "-L", "list.txt")
    assert not (tmp_path / "1UYD_out").exists()
    (kept,), _ = tpocket(tmp_path, [GOOD], "-k", "-L", "list.txt")
    assert (tmp_path / "1UYD_out").is_dir()
    assert kept["NB_PCK"] == default["NB_PCK"] != "-1"
    usage = subprocess.run([TPOCKET], capture_output=True, timeout=60).stdout
    assert b"-k " in usage


def test_fpocket_options_still_reach_fpocket(tmp_path):
    (default,), _ = tpocket(tmp_path, [GOOD], "-L", "list.txt")
    (restricted,), _ = tpocket(tmp_path, [GOOD], "-m", "3.6", "-L", "list.txt", "--keep_chains", "A")
    assert 0 < int(restricted["NB_PCK"]) < int(default["NB_PCK"])
