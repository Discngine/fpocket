"""Issue #232: write_pockets_single_mmcif and write_pocket_mmcif_DB wrote to
the file before checking that it could be opened.

The energy grid part of the issue (energy.c) is not tested: that code only
runs with -x and a topology file, which the repository has no sample of."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


@pytest.mark.parametrize("blocked,args,other_output", [
    # write_pockets_single_mmcif
    ("1UYD_out.cif", [], "pockets/pocket1_atm.cif"),
    # write_pocket_mmcif_DB: -d writes the pocket files in the output directory
    ("pocket1_env_atm.cif", ["-d"], "pocket2_env_atm.cif"),
])
def test_mmcif_output_file_that_cannot_be_opened(tmp_path, blocked, args, other_output):
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), tmp_path)
    # a directory where fpocket wants to write the file: fopen fails
    os.makedirs(tmp_path / "1UYD_out" / blocked)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.cif"), *args],
                            capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]  # an error, not a crash
    assert blocked + " could not be opened" in stderr
    assert "Sanitizer" not in stderr and "runtime error" not in stderr
    # the rest of the output is still written
    assert os.path.getsize(tmp_path / "1UYD_out" / other_output) > 0
