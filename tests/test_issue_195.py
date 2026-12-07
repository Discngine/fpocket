"""Issue #195: -p dropped every pocket that was not 100% apolar."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def apolar_proportions(tmp_path, *args):
    """Apolar alpha sphere proportion of every pocket found on 1UYD."""
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    shutil.rmtree(tmp_path / "1UYD_out", ignore_errors=True)
    result = subprocess.run([FPOCKET, "-f", "1UYD.pdb", *args], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    with open(tmp_path / "1UYD_out" / "1UYD_info.txt") as f:
        return [float(line.split(":")[1]) for line in f
                if "Apolar alpha sphere proportion" in line]


def test_min_apolar_proportion_keeps_the_pockets_above_the_threshold(tmp_path):
    default = apolar_proportions(tmp_path)
    assert len(default) > 5
    assert apolar_proportions(tmp_path, "-p", "0.0") == default
    for threshold in (0.01, 0.3, 0.6):
        # the proportions are printed with three decimals
        expected = [p for p in default if p >= threshold + 0.0005]
        borderline = [p for p in default if abs(p - threshold) < 0.0005]
        kept = apolar_proportions(tmp_path, "-p", str(threshold))
        assert 0 < len(expected) < len(default) or threshold == 0.01
        assert kept[:len(expected)] == expected or borderline
        assert len(expected) <= len(kept) <= len(expected) + len(borderline)
        assert all(p >= threshold - 0.0005 for p in kept)


def test_threshold_above_every_pocket_gives_none(tmp_path):
    default = apolar_proportions(tmp_path)
    assert max(default) < 0.99
    assert apolar_proportions(tmp_path, "-p", "0.99") == []
