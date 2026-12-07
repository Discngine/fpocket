"""Issue #238: the atom densities written in the B-factor column were divided
by the number of snapshots twice."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOT = os.path.join(REPO, "data", "sample", "mdpocket", "2yex.pdb")


def run_mdpocket(tmp_path, n_copies):
    """mdpocket on a list holding n_copies times the same snapshot."""
    run_dir = tmp_path / ("x%d" % n_copies)
    run_dir.mkdir()
    shutil.copy(SNAPSHOT, run_dir)
    (run_dir / "list.txt").write_text("2yex.pdb\n" * n_copies)
    result = subprocess.run([MDPOCKET, "--pdb_list", "list.txt"],
                            cwd=str(run_dir), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return run_dir


def bfactors(path):
    return [float(line[60:66]) for line in open(path) if line.startswith(("ATOM", "HETATM"))]


def test_atom_density_independent_of_number_of_identical_snapshots(tmp_path):
    once = run_mdpocket(tmp_path, 1)
    four = run_mdpocket(tmp_path, 4)
    # The averaged grids are the same...
    for name in ("mdpout_dens_grid.dx", "mdpout_freq_grid.dx"):
        assert (once / name).read_text() == (four / name).read_text()
    # ...so their projection on the atoms must be the same too.
    b1 = bfactors(once / "mdpout_all_atom_pdensities.pdb")
    b4 = bfactors(four / "mdpout_all_atom_pdensities.pdb")
    assert len(b1) > 1000 and max(b1) > 1.0
    assert b1 == b4
