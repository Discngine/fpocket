"""Issue #239: mdpocket crashed on bad or edge-case input."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOT = os.path.join(REPO, "data", "sample", "mdpocket", "2yex.pdb")

# Five atoms: too few for fpocket to find a pocket.
TINY_PDB = """\
ATOM      1  N   ALA A   1       0.000   0.000   0.000  1.00  0.00           N
ATOM      2  CA  ALA A   1       1.458   0.000   0.000  1.00  0.00           C
ATOM      3  C   ALA A   1       2.009   1.420   0.000  1.00  0.00           C
ATOM      4  O   ALA A   1       1.251   2.390   0.000  1.00  0.00           O
ATOM      5  CB  ALA A   1       1.988  -0.773  -1.199  1.00  0.00           C
END
"""


def run_mdpocket(tmp_path, *args, env=None):
    shutil.copy(SNAPSHOT, tmp_path)
    (tmp_path / "tiny.pdb").write_text(TINY_PDB)
    (tmp_path / "one.txt").write_text("2yex.pdb\n")
    result = subprocess.run([MDPOCKET, *args], cwd=str(tmp_path), env=env,
                            capture_output=True, timeout=600)
    return result, result.stderr.decode(errors="replace")


def assert_clean_failure(result, stderr, message):
    """Exit status 1 with an error message: no signal, no sanitizer report."""
    assert message in stderr, stderr[-2000:]
    assert "runtime error" not in stderr and "Sanitizer" not in stderr, stderr[-2000:]
    assert result.returncode == 1


def test_no_pocket_in_any_snapshot(tmp_path):
    """search_pocket returns NULL for every snapshot when the scratch files
    cannot be created: the grids were never allocated, then dereferenced."""
    env = dict(os.environ, TMPDIR=str(tmp_path / "nonexistent"))
    result, stderr = run_mdpocket(tmp_path, "--pdb_list", "one.txt", env=env)
    assert_clean_failure(result, stderr, "! No pocket found in any snapshot")


def test_first_snapshot_without_pocket(tmp_path):
    """The grids are created on the first snapshot that has pockets, not only
    on the first of the list."""
    (tmp_path / "list.txt").write_text("tiny.pdb\n2yex.pdb\n")
    result, stderr = run_mdpocket(tmp_path, "--pdb_list", "list.txt")
    assert "runtime error" not in stderr and "Sanitizer" not in stderr, stderr[-2000:]
    assert result.returncode == 0
    values = []
    with open(tmp_path / "mdpout_dens_grid.dx") as f:
        for line in f:
            if line[0].isdigit():
                values += [float(v) for v in line.split()]
    assert max(values) > 0


@pytest.mark.parametrize("fmt", ["netcdf", "foo"])
@pytest.mark.parametrize("characterize", [False, True])
def test_unsupported_trajectory_format(tmp_path, fmt, characterize):
    """No molfile plugin is registered for netcdf or for an unknown format."""
    args = ["--trajectory_file", "traj.x", "--trajectory_format", fmt, "-f", "2yex.pdb"]
    if characterize:
        args += ["--selected_pocket", "2yex.pdb"]
    result, stderr = run_mdpocket(tmp_path, *args)
    assert_clean_failure(result, stderr, "! Unknown or unsupported trajectory format '%s'" % fmt)


def test_missing_pdb_list(tmp_path):
    result, stderr = run_mdpocket(tmp_path, "-L", "nonexistent.txt")
    assert_clean_failure(result, stderr, "! File nonexistent.txt doesn't exist")


def test_missing_selected_pocket(tmp_path):
    result, stderr = run_mdpocket(tmp_path, "--pdb_list", "one.txt",
                                  "--selected_pocket", "nonexistent.pdb")
    assert_clean_failure(result, stderr, "! The selected pocket file 'nonexistent.pdb'")
