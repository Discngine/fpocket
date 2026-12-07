"""Issue #230: init_def_fparams left pointer members uninitialised."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

# Fill fresh heap memory with a non-zero pattern, so that a member that is
# never initialised does not look like NULL by chance. ASAN_OPTIONS only has
# an effect on an AddressSanitizer build, MALLOC_PERTURB_ on a glibc build.
POISON = {"MALLOC_PERTURB_": "165",
          "ASAN_OPTIONS": "detect_leaks=0:max_malloc_fill_size=100000:malloc_fill_byte=165"}


@pytest.mark.parametrize("args", [["-a", "Z"], ["-r", "1224:PU8"], []])
def test_unset_pointer_parameters_are_null(tmp_path, args):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", "1UYD.pdb"] + args, cwd=str(tmp_path),
                            capture_output=True, timeout=600, env=dict(os.environ, **POISON))
    assert result.returncode in (0, 1), result.stderr.decode(errors="replace")[-3000:]
    assert b"AddressSanitizer" not in result.stderr
