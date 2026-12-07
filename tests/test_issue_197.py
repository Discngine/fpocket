"""Issue #197: a pocket with a single alpha sphere had a NaN alpha sphere
density (0/0), hence a NaN score, and a maximum sphere distance of -1."""
import math
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def parse_info_txt(path):
    """One {label: value string} dict per pocket of an _info.txt file."""
    pockets = []
    with open(path) as f:
        for line in f:
            if line.startswith("Pocket"):
                pockets.append({})
            elif ":" in line and pockets:
                label, value = line.rsplit(":", 1)
                pockets[-1][label.strip()] = value.strip()
    return pockets


def test_single_sphere_pockets_have_finite_descriptors(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", "1UYD.pdb", "-i", "1"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    info = tmp_path / "1UYD_out" / "1UYD_info.txt"
    assert "nan" not in info.read_text().lower()

    pockets = parse_info_txt(info)
    single = [p for p in pockets if float(p["Number of Alpha Spheres"]) == 1]
    assert single, "the test needs pockets with one alpha sphere"
    for p in pockets:
        for label, value in p.items():
            assert math.isfinite(float(value)), "%s = %s" % (label, value)
    for p in single:
        assert float(p["Alpha sphere density"]) == 0.0
        assert float(p["Cent. of mass - Alpha Sphere max dist"]) == 0.0
    # Pockets are sorted by score: with NaN scores the order was arbitrary.
    scores = [float(p["Score"]) for p in pockets]
    assert scores == sorted(scores, reverse=True)
