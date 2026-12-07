"""Issue #249: tests/test_release_fixes.py located bin/ and data/sample from
the current directory, and its unwritable-folder test failed for root."""
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASE_TESTS = os.path.join(HERE, "test_release_fixes.py")
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


def run_pytest(args, cwd, prefix=()):
    return subprocess.run([*prefix, sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                           RELEASE_TESTS, *args],
                          cwd=str(cwd), env=ENV, capture_output=True, timeout=900)


def test_release_tests_run_from_another_directory(tmp_path):
    result = run_pytest(["-k", "version_flag or missing_input or successful_run"], tmp_path)
    assert result.returncode == 0, result.stdout.decode(errors="replace")[-3000:]
    assert b"4 passed" in result.stdout


def test_unwritable_folder_test_is_skipped_for_root(tmp_path):
    """Run the test in a user namespace where the user is root (unshare -r)."""
    unshare = shutil.which("unshare")
    if unshare is None or subprocess.run([unshare, "-r", "true"], capture_output=True).returncode != 0:
        pytest.skip("unshare -r is not available")
    result = run_pytest(["-k", "unwritable_output_folder", "-rs"], tmp_path, prefix=(unshare, "-r"))
    assert result.returncode == 0, result.stdout.decode(errors="replace")[-3000:]
    assert b"1 skipped" in result.stdout
