"""Issue #216: descriptor names that did not match their value. In
_info.json, `flexibility` (the mean B-factor normalised over the pockets) is
now `normalized_flexibility` and `center_of_mass_alpha_sphere_max_dist` (the
largest distance between two alpha sphere centres) is `alpha_sphere_max_pair_dist`.
The pocket file headers no longer call the normalised value a mean B-factor.
The labels of _info.txt are unchanged."""
import itertools
import json
import math
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


@pytest.fixture(scope="module")
def outputs(tmp_path_factory):
    """Output directories of fpocket on 1UYD, read as PDB and as mmCIF."""
    dirs = {}
    for filename in ("1UYD.pdb", "1UYD.cif"):
        tmp_path = tmp_path_factory.mktemp("issue216")
        shutil.copy(os.path.join(SAMPLE, filename), tmp_path)
        result = subprocess.run([FPOCKET, "-f", filename], cwd=str(tmp_path),
                                capture_output=True, timeout=600)
        assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
        dirs[filename] = tmp_path / "1UYD_out"
    return dirs


def info_txt(path):
    pockets = []
    for line in path.read_text().splitlines():
        if line.startswith("Pocket"):
            pockets.append({})
        elif ":" in line and pockets:
            label, value = line.rsplit(":", 1)
            pockets[-1][label.strip()] = float(value)
    return pockets


def test_json_keys(outputs):
    out = outputs["1UYD.pdb"]
    pockets = json.loads((out / "1UYD_info.json").read_text())["pockets"]
    txt = info_txt(out / "1UYD_info.txt")
    assert len(pockets) == len(txt) > 1
    for pj, pt in zip(pockets, txt):
        # the names used up to 4.2.4 are kept next to the new ones
        assert pj["flexibility"] == pj["normalized_flexibility"]
        assert pj["center_of_mass_alpha_sphere_max_dist"] == pj["alpha_sphere_max_pair_dist"]
        # _info.txt keeps its labels
        assert pj["normalized_flexibility"] == pytest.approx(pt["Flexibility"], abs=1e-3)
        assert pj["alpha_sphere_max_pair_dist"] == pytest.approx(
            pt["Cent. of mass - Alpha Sphere max dist"], abs=1e-3)
        assert 0.0 <= pj["normalized_flexibility"] <= 1.0


def test_max_pair_dist_is_the_largest_distance_between_sphere_centres(outputs):
    out = outputs["1UYD.pdb"]
    pockets = json.loads((out / "1UYD_info.json").read_text())["pockets"]
    for pocket in pockets[:5]:
        vert = out / "pockets" / ("pocket%d_vert.pqr" % pocket["pocket"])
        centres = [(float(line[30:38]), float(line[38:46]), float(line[46:54]))
                   for line in vert.read_text().splitlines() if line.startswith("ATOM")]
        assert len(centres) == pocket["number_of_alpha_spheres"]
        largest = max(math.dist(a, b) for a, b in itertools.combinations(centres, 2))
        assert pocket["alpha_sphere_max_pair_dist"] == pytest.approx(largest, abs=0.01)


@pytest.mark.parametrize("filename, pocket_files", [
    ("1UYD.pdb", ("pocket1_atm.pdb", "pocket1_vert.pqr")),
    ("1UYD.cif", ("pocket1_atm.cif",)),
])
def test_pocket_headers_do_not_announce_a_mean_bfactor(outputs, filename, pocket_files):
    out = outputs[filename]
    flex = json.loads((out / "1UYD_info.json").read_text())["pockets"][0]["normalized_flexibility"]
    for name in pocket_files:
        lines = [line for line in (out / "pockets" / name).read_text().splitlines()
                 if "B-factor" in line and " : " in line]
        assert len(lines) == 1, name
        label, value = lines[0].rsplit(" : ", 1)
        assert "Normalized mean B-factor" in label, name
        assert float(value) == pytest.approx(flex, abs=1e-3)
