"""Issue #240: mdpocket --druggability_score and --output_all_snapshots were
declared as options taking an argument, and -a had no effect."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOTS = os.path.join(REPO, "data", "sample", "mdpocket")
DRUG_SCORE_HEADER = "-S (Map drug score to density map!)"


def run_mdpocket(tmp_path, *args):
    for name in ("2yex.pdb", "3ot3.pdb"):
        shutil.copy(os.path.join(SNAPSHOTS, name), tmp_path)
    (tmp_path / "list.txt").write_text("2yex.pdb\n3ot3.pdb\n")
    result = subprocess.run([MDPOCKET, "--pdb_list", "list.txt", *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]


@pytest.mark.parametrize("flag", ["--druggability_score", "-S"])
def test_druggability_score_as_last_option(tmp_path, flag):
    run_mdpocket(tmp_path, flag)
    assert DRUG_SCORE_HEADER in (tmp_path / "mdpout_dens_grid.dx").read_text()


def test_druggability_score_does_not_swallow_next_option(tmp_path):
    run_mdpocket(tmp_path, "--druggability_score", "--output_prefix", "zz")
    assert DRUG_SCORE_HEADER in (tmp_path / "zz_dens.dx").read_text()
    assert not (tmp_path / "mdpout_dens_grid.dx").exists()


def test_without_flags(tmp_path):
    run_mdpocket(tmp_path)
    assert DRUG_SCORE_HEADER not in (tmp_path / "mdpout_dens_grid.dx").read_text()
    assert not (tmp_path / "2yex_out.pdb").exists()


@pytest.mark.parametrize("args", [["--output_all_snapshots"], ["-a"],
                                  ["--output_all_snapshots", "--output_prefix", "zz"]])
def test_output_all_snapshots(tmp_path, args):
    """One <snapshot>_out.pdb per snapshot, with as many atoms as the
    snapshot-independent density file has for the first snapshot."""
    run_mdpocket(tmp_path, *args)
    prefix = "zz" if "zz" in args else "mdpout"
    first = (tmp_path / "2yex_out.pdb").read_text()
    assert first == (tmp_path / (prefix + "_all_atom_pdensities.pdb")).read_text()
    assert first.count("\nATOM") > 1000
    assert (tmp_path / "3ot3_out.pdb").read_text().count("\nATOM") > 1000
