"""Issue #204: -e b clustered on a third of the Manhattan distance, and the
correlation measures were accepted for -e."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, *args):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    return subprocess.run([FPOCKET, "-f", "1UYD.pdb", *args], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


def pocket_spheres(tmp_path):
    """{pocket number: [(x, y, z), ...]} from the alpha sphere centres."""
    pockets = {}
    with open(tmp_path / "1UYD_out" / "1UYD_pockets.pqr") as f:
        for line in f:
            if line.startswith("ATOM"):
                xyz = tuple(float(line[i:i + 8]) for i in (30, 38, 46))
                pockets.setdefault(int(line[22:26]), []).append(xyz)
    return pockets


def manhattan(a, b):
    return sum(abs(u - v) for u, v in zip(a, b))


def n_components(points, cutoff):
    """Number of groups of points linked by steps of at most cutoff."""
    todo = set(range(len(points)))
    n = 0
    while todo:
        n += 1
        stack = [todo.pop()]
        while stack:
            i = stack.pop()
            near = [j for j in todo if manhattan(points[i], points[j]) <= cutoff]
            todo.difference_update(near)
            stack.extend(near)
    return n


@pytest.mark.parametrize("cutoff", [2.4, 4.0])
def test_single_linkage_uses_the_manhattan_distance(tmp_path, cutoff):
    result = run(tmp_path, "-e", "b", "-C", "s", "-D", str(cutoff))
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    pockets = pocket_spheres(tmp_path)
    assert len(pockets) > 1
    tolerance = 0.01  # the coordinates are written with three decimals
    # A single linkage cluster is linked by steps of at most the cutoff...
    for number, spheres in pockets.items():
        assert n_components(spheres, cutoff + tolerance) == 1, "pocket %d" % number
    # ... and two clusters are further apart than the cutoff.
    numbers = sorted(pockets)
    for i, first in enumerate(numbers):
        for second in numbers[i + 1:]:
            closest = min(manhattan(a, b) for a in pockets[first] for b in pockets[second])
            assert closest > cutoff - tolerance, "pockets %d and %d" % (first, second)


@pytest.mark.parametrize("measure", ["c", "u", "x", "a", "s", "k", "z", "euclid"])
def test_other_measures_are_rejected(tmp_path, measure):
    result = run(tmp_path, "-e", measure)
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"! Invalid distance measure" in result.stderr
    assert not (tmp_path / "1UYD_out").exists()


@pytest.mark.parametrize("measure", ["e", "b"])
def test_documented_measures_are_accepted(tmp_path, measure):
    result = run(tmp_path, "--clustering_distance_measure", measure)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert len(pocket_spheres(tmp_path)) > 1
