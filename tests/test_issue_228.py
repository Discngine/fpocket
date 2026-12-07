"""Issue #228: a missing input file gave an out-of-bounds access in
fopen_pdb_check_case (short names) or a garbage allocation (mmCIF)."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, name):
    return subprocess.run([FPOCKET, "-f", name], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


@pytest.mark.parametrize("name", ["a.pdb", "a.cif", "nonexist.cif", "nonexist.pdb"])
def test_missing_input_file_is_reported(tmp_path, name):
    result = run(tmp_path, name)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]
    assert "Sanitizer" not in stderr and "overflow" not in stderr, stderr[-3000:]
    assert "! File %s does not exist" % name in stderr


def test_missing_input_file_name_is_reported_as_given(tmp_path):
    """The 4 letters before the extension were left lower-cased."""
    result = run(tmp_path, "MiXeD123.pdb")
    assert result.returncode == 1
    assert b"! File MiXeD123.pdb does not exist" in result.stderr


@pytest.mark.parametrize("ext", ["pdb", "cif"])
def test_pdb_code_case_is_still_tried(tmp_path, ext):
    """1uyd.pdb is not there, 1UYD.pdb is: it must still be found."""
    shutil.copy(os.path.join(SAMPLE, "1UYD." + ext), str(tmp_path))
    result = run(tmp_path, "1uyd." + ext)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert (tmp_path / "1UYD_out" / "1UYD_info.txt").is_file()
