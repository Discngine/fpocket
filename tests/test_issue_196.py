"""Issue #196: -r with a ligand that is not found returned one pocket
containing every alpha sphere."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, name, *args):
    shutil.copy(os.path.join(SAMPLE, name), tmp_path)
    return subprocess.run([FPOCKET, "-f", name, *args], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


def alpha_spheres(tmp_path, code):
    with open(os.path.join(str(tmp_path), code + "_out", code + "_info.txt")) as f:
        return [int(line.split(":")[1]) for line in f if "Number of Alpha Spheres" in line]


@pytest.mark.parametrize("name", ["1UYD.pdb", "1UYD.cif"])
@pytest.mark.parametrize("ligand", ["9999:XXX:A", "1224:XXX:A", "1224:PU8:B", "9999:PU8:A",
                                    "9999:PU8"])
def test_unknown_ligand_is_an_error(tmp_path, name, ligand):
    result = run(tmp_path, name, "-r", ligand)
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"was not found" in result.stderr
    assert b"AddressSanitizer" not in result.stderr
    info = tmp_path / "1UYD_out" / "1UYD_info.txt"
    assert not info.exists() or info.read_text() == ""


@pytest.mark.parametrize("name", ["1UYD.pdb", "1UYD.cif"])
def test_unknown_ligand_chain_is_an_error(tmp_path, name):
    result = run(tmp_path, name, "-a", "Z")
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"was not found" in result.stderr


@pytest.mark.parametrize("name", ["1UYD.pdb", "1UYD.cif"])
def test_existing_ligand_still_gives_its_pocket(tmp_path, name):
    result = run(tmp_path, name, "-r", "1224:PU8:A")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    spheres = alpha_spheres(tmp_path, "1UYD")
    assert len(spheres) == 1 and 50 < spheres[0] < 400


def test_existing_ligand_chain(tmp_path):
    result = run(tmp_path, "1g50.cif", "-a", "B")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert len(alpha_spheres(tmp_path, "1g50")) == 1
