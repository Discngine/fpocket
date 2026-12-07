"""Issue #225: structures of one to three atoms crashed in init_coord_grid
(negative grid size), and were not rejected with a clear message."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run_first_atoms(tmp_path, n):
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        atoms = [line for line in f if line.startswith("ATOM")][:n]
    (tmp_path / "tiny.pdb").write_text("".join(atoms))
    return subprocess.run([FPOCKET, "-f", "tiny.pdb"], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


@pytest.mark.parametrize("n", [1, 2, 3])
def test_too_few_atoms_are_rejected(tmp_path, n):
    result = run_first_atoms(tmp_path, n)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]
    assert "! Too few atoms" in stderr
    assert "malloc" not in stderr
    assert "Sanitizer" not in stderr and "runtime error" not in stderr
    assert "qhull" not in stderr.lower()


@pytest.mark.parametrize("n", [4, 12])
def test_small_structure_runs(tmp_path, n):
    result = run_first_atoms(tmp_path, n)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
