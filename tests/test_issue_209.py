"""Issue #209: the input (and output) format was detected with strstr on the
whole path, so a directory name containing ".cif" or ".pdb" decided it."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, directory, source, name=None):
    """Copy data/sample/<source> to tmp_path/<directory>/<name>, run fpocket
    on it from tmp_path and return the output directory."""
    name = name or source
    os.makedirs(os.path.join(str(tmp_path), directory), exist_ok=True)
    shutil.copy(os.path.join(SAMPLE, source), os.path.join(str(tmp_path), directory, name))
    result = subprocess.run([FPOCKET, "-f", os.path.join(directory, name)], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return os.path.join(str(tmp_path), directory, os.path.splitext(name)[0] + "_out")


@pytest.mark.parametrize("directory, ext, other", [("my.cif_dir", "pdb", "cif"),
                                                   ("my.pdb_dir", "cif", "pdb")])
def test_format_is_given_by_the_file_extension(tmp_path, directory, ext, other):
    expected = run(tmp_path, "plain", "1UYD." + ext)
    out = run(tmp_path, directory, "1UYD." + ext)
    # same format as the input, and the same content as from a plain directory
    # (in my.pdb_dir, the vertices of the .cif file were written as PDB lines)
    assert not os.path.exists(os.path.join(out, "1UYD_out." + other))
    with open(os.path.join(out, "1UYD_out." + ext)) as f1, \
         open(os.path.join(expected, "1UYD_out." + ext)) as f2:
        assert f1.read() == f2.read()


@pytest.mark.parametrize("name, written", [("1UYD.PDB", "1UYD_out.pdb"), ("1UYD.CIF", "1UYD_out.cif")])
def test_extension_case_is_ignored(tmp_path, name, written):
    out = run(tmp_path, "upper", "1UYD." + name[-3:].lower(), name)
    assert os.path.isfile(os.path.join(out, written))
    assert os.path.isfile(os.path.join(out, "1UYD_info.txt"))
