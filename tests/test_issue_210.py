"""Issue #210: the Monte Carlo volume of a pocket was seeded with the time, so
it changed from run to run, and its sampling box could miss a part of the
pocket (`else if` between the lower and the upper bound of each axis)."""
import os
import re
import shutil
import subprocess
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

CORRECTION = -1.6  # get_verts_volume_ptr(..., -1.6): radius = alpha sphere radius - 1.6


def run_fpocket(directory, filename, *args):
    os.makedirs(directory)
    shutil.copy(os.path.join(SAMPLE, filename), directory)
    result = subprocess.run([FPOCKET, "-f", filename, *args], cwd=str(directory),
                            capture_output=True, timeout=1200)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return directory / (os.path.splitext(filename)[0] + "_out")


def volumes(out, code):
    text = (out / (code + "_info.txt")).read_text()
    return [float(v) for v in re.findall(r"Volume :\s+([-\d.naif]+)", text)]


def test_volume_is_reproducible(tmp_path):
    first = run_fpocket(tmp_path / "run1", "1UYD.pdb")
    time.sleep(1.1)  # the seed was time(NULL), in seconds
    second = run_fpocket(tmp_path / "run2", "1UYD.pdb")
    assert len(volumes(first, "1UYD")) > 1
    assert volumes(first, "1UYD") == volumes(second, "1UYD")
    for name in ("1UYD_info.txt", "1UYD_out.pdb", "1UYD_pockets.pqr"):
        assert (first / name).read_bytes() == (second / name).read_bytes(), name


def pocket_spheres(path):
    """(x, y, z, radius used for the volume) of the alpha spheres of a pocket."""
    return [(float(line[30:38]), float(line[38:46]), float(line[46:54]),
             float(line[66:71]) + CORRECTION)
            for line in path.read_text().splitlines() if line.startswith("ATOM")]


def box_before_fix(spheres):
    """The sampling box as fpocket computed it before the fix."""
    lo = hi = None
    for x, y, z, r in spheres:
        centre = (x, y, z)
        if lo is None:
            lo = [c - r + 2 * CORRECTION for c in centre]
            hi = [c + r for c in centre]
            continue
        for k in range(3):
            if lo[k] > centre[k] - r + 2 * CORRECTION:
                lo[k] = centre[k] - r + 2 * CORRECTION
            elif hi[k] < centre[k] + r:
                hi[k] = centre[k] + r
    return lo, hi


def grid_volume(spheres, step=0.25):
    """Volume of the union of the spheres, counted on a regular grid."""
    lo = [min(s[k] - s[3] for s in spheres) for k in range(3)]
    hi = [max(s[k] + s[3] for s in spheres) for k in range(3)]
    n = [int((hi[k] - lo[k]) / step) + 1 for k in range(3)]
    inside = 0
    for i in range(n[0]):
        x = lo[0] + (i + 0.5) * step
        # (y, z, squared radius of the section of the sphere at this x)
        at_x = [(sy, sz, r * r - (sx - x) ** 2) for sx, sy, sz, r in spheres]
        for j in range(n[1]):
            y = lo[1] + (j + 0.5) * step
            at_xy = [(sz, r2 - (sy - y) ** 2) for sy, sz, r2 in at_x]
            at_xy = [(sz, r2) for sz, r2 in at_xy if r2 > 0]
            for k in range(n[2]):
                z = lo[2] + (k + 0.5) * step
                if any((sz - z) ** 2 < r2 for sz, r2 in at_xy):
                    inside += 1
    return inside * step ** 3


def test_volume_box_contains_the_whole_pocket(tmp_path):
    """Pockets of 4URL whose sampling box used to be truncated: the volume
    must agree with a volume counted on a grid."""
    out = run_fpocket(tmp_path / "run", "4URL.pdb", "-v", "4000")
    vols = volumes(out, "4URL")
    checked = 0
    for number, volume in enumerate(vols, start=1):
        spheres = pocket_spheres(out / "pockets" / ("pocket%d_vert.pqr" % number))
        lo, hi = box_before_fix(spheres)
        lost = max(max(s[k] + s[3] for s in spheres) - hi[k] for k in range(3))
        if lost < 0.3:
            continue
        checked += 1
        reference = grid_volume(spheres)
        assert abs(volume - reference) / reference < 0.008, \
            "pocket %d: volume %.1f, expected %.1f" % (number, volume, reference)
    assert checked, "the test needs a pocket whose box was truncated before the fix"
