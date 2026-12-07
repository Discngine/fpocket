"""Issue #246: src/check.c no longer compiled and the `check`/`test` targets
ran its missing binary. The file is removed and the targets run pytest."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_check_c_is_gone():
    assert not os.path.exists(os.path.join(REPO, "src", "check.c"))
    assert not os.path.exists(os.path.join(REPO, "headers", "check.h"))
    makefile = open(os.path.join(REPO, "makefile")).read()
    assert "check.o" not in makefile and "pcheck" not in makefile


@pytest.mark.parametrize("target", ["check", "test"])
def test_make_target_runs_pytest(target):
    if shutil.which("make") is None:
        pytest.skip("make is not available")
    # -n: print the commands without running them (no recursive test run)
    result = subprocess.run(["make", "-n", target], cwd=REPO, capture_output=True, timeout=60)
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    assert result.stdout.decode().split() == ["python3", "-m", "pytest"]
