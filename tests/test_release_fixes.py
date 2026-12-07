"""Regression tests for the fixes made in fpocket 4.2.5."""
import json
import os
import re
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

AA_ORDER = ["ala", "arg", "asn", "asp", "cys", "gln", "glu", "gly", "his", "ile",
            "leu", "lys", "met", "phe", "pro", "ser", "thr", "trp", "tyr", "val"]


def run_fpocket(tmp_path, filename, *args, env=None):
    shutil.copy(os.path.join(SAMPLE, filename), tmp_path)
    return subprocess.run([FPOCKET, "-f", str(tmp_path / filename), *args],
                          capture_output=True, env=env, timeout=600)


def parse_info_txt(path):
    """Return a list of {label: value} dicts, one per pocket, from _info.txt."""
    pockets = []
    for line in open(path):
        if line.startswith("Pocket"):
            pockets.append({})
        elif ":" in line and pockets:
            label, value = line.rsplit(":", 1)
            pockets[-1][label.strip()] = float(value)
    return pockets


@pytest.mark.parametrize("filename", ["1UYD.pdb", "1UYD.cif"])
def test_info_json_matches_info_txt(tmp_path, filename):
    result = run_fpocket(tmp_path, filename)
    assert result.returncode == 0
    out = tmp_path / "1UYD_out"
    data = json.load(open(out / "1UYD_info.json"))
    txt = parse_info_txt(out / "1UYD_info.txt")

    assert re.fullmatch(r"\d+\.\d+\.\d+", data["fpocket_version"])
    assert len(data["pockets"]) == len(txt) > 0
    for i, (pj, pt) in enumerate(zip(data["pockets"], txt)):
        assert pj["pocket"] == i + 1
        assert pj["score"] == pytest.approx(pt["Score"], abs=1e-3)
        assert pj["druggability_score"] == pytest.approx(pt["Druggability Score"], abs=1e-3)
        assert pj["number_of_alpha_spheres"] == pt["Number of Alpha Spheres"]
        assert pj["volume"] == pytest.approx(pt["Volume"], abs=1e-3)
        assert pj["normalized_flexibility"] == pytest.approx(pt["Flexibility"], abs=1e-3)


def test_db_output_amino_acid_header_order(tmp_path):
    """The -d table must label aa_compo columns in headers/aa.h order."""
    result = run_fpocket(tmp_path, "1UYD.pdb", "-d")
    header = result.stdout.split(b"\n")[0].decode().split()
    start = header.index("ala")
    assert header[start:start + 20] == AA_ORDER


def test_unwritable_tmpdir_does_not_crash(tmp_path):
    env = dict(os.environ, TMPDIR=str(tmp_path / "does_not_exist"))
    result = run_fpocket(tmp_path, "1UYD.pdb", env=env)
    assert result.returncode == 1, result.stderr  # an error, not a segmentation fault
    assert b"Cannot write scratch files" in result.stderr


@pytest.mark.skipif(hasattr(os, "geteuid") and os.geteuid() == 0,
                    reason="root ignores the permission bits this test relies on")
def test_unwritable_output_folder_fails(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    os.chmod(tmp_path, 0o555)
    try:
        result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.pdb")],
                                capture_output=True, timeout=600)
    finally:
        os.chmod(tmp_path, 0o755)
    assert result.returncode == 1
    assert b"Cannot create the output directory" in result.stderr


def test_missing_input_fails(tmp_path):
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "missing.pdb")],
                            capture_output=True, timeout=60)
    assert result.returncode == 1


def test_successful_run_exits_zero(tmp_path):
    assert run_fpocket(tmp_path, "1UYD.pdb").returncode == 0


@pytest.mark.parametrize("binary", [FPOCKET, MDPOCKET])
def test_version_flag(binary):
    result = subprocess.run([binary, "--version"], capture_output=True, timeout=60)
    assert result.returncode == 0
    assert re.fullmatch(rb"(fpocket|mdpocket) \d+\.\d+\.\d+\n", result.stdout)


def test_mdpocket_help_with_long_program_path(tmp_path):
    """mdpocket copied argv into 8-byte buffers (PR #183); a long argv[0]
    made glibc abort with 'malloc(): corrupted top size'."""
    long_dir = tmp_path / ("d" * 120)
    long_dir.mkdir()
    exe = long_dir / "mdpocket"
    shutil.copy(MDPOCKET, exe)
    result = subprocess.run([str(exe), "-h"], capture_output=True, timeout=60)
    assert result.returncode >= 0  # not killed by a signal (abort/segfault)
