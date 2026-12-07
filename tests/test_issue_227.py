"""Issue #227: -w with a long argument overflowed a 10-byte buffer."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, binary, *args):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    return subprocess.run([binary, *args], cwd=str(tmp_path), capture_output=True, timeout=600)


@pytest.mark.parametrize("value", ["pdb_and_mmcif_please", "mmcif_", "x", "pd"])
def test_invalid_write_mode_is_an_error(tmp_path, value):
    result = run(tmp_path, FPOCKET, "-f", "1UYD.pdb", "-w", value)
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"! Invalid writing mode" in result.stderr
    assert not (tmp_path / "1UYD_out").exists()


@pytest.mark.parametrize("value,pdb,cif", [("d", True, False), ("default", True, False),
                                           ("p", True, False), ("pdb", True, False),
                                           ("m", False, True), ("cif", False, True),
                                           ("mmcif", False, True),
                                           ("b", True, True), ("both", True, True)])
def test_documented_write_modes(tmp_path, value, pdb, cif):
    result = run(tmp_path, FPOCKET, "-f", "1UYD.pdb", "--write_mode", value)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    out = tmp_path / "1UYD_out"
    assert (out / "1UYD_out.pdb").exists() == pdb
    assert (out / "1UYD_out.cif").exists() == cif


def test_mdpocket_selected_pocket_option_is_not_a_write_mode(tmp_path):
    """mdpocket -w names a pocket file; the fpocket parser sees it too and
    must neither overflow nor reject it."""
    (tmp_path / "snapshots.txt").write_text("1UYD.pdb\n")
    result = run(tmp_path, MDPOCKET, "-L", "snapshots.txt", "-w", "pocket_selection_file.pdb")
    assert b"buffer overflow" not in result.stderr
    assert b"AddressSanitizer" not in result.stderr
    assert b"Invalid writing mode" not in result.stderr
    assert result.returncode in (0, 1), result.stderr.decode(errors="replace")[-3000:]
