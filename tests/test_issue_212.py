"""Issue #212: structure B-factor statistics used by the B-factor filter of
alpha spheres. The minimum was always 0, and the average summed over all
atoms but divided by the number of heavy atoms."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def protein(name="1UYD"):
    with open(os.path.join(SAMPLE, name + ".pdb")) as f:
        return [line for line in f if line.startswith("ATOM")]


def far_atom(serial, name, element, offset, bfactor):
    """An isolated atom 60 A and more away from 1UYD and 1ATP."""
    return ("HETATM%5d %-4s FE  Z 900    %8.3f%8.3f%8.3f  1.00%6.2f          %2s  \n"
            % (serial, name, 100.0 + offset, 100.0, 100.0, bfactor, element))


def pockets(tmp_path, name, lines):
    (tmp_path / (name + ".pdb")).write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", name + ".pdb"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    with open(tmp_path / (name + "_out") / (name + "_info.txt")) as f:
        return [line for line in f if "olume" not in line]


def test_hydrogen_bfactors_do_not_count(tmp_path):
    """Hydrogens are not part of the average, the minimum and the maximum:
    their B-factors change nothing."""
    low = protein("1ATP") + [far_atom(9000 + i, "H%d" % i, "H", 2.0 * i, 0.0) for i in range(300)]
    high = protein("1ATP") + [far_atom(9000 + i, "H%d" % i, "H", 2.0 * i, 900.0) for i in range(300)]
    assert pockets(tmp_path, "low", low) == pockets(tmp_path, "high", high)


def test_minimum_bfactor_is_read_from_the_structure(tmp_path):
    """The filter depends on the B-factor range of the structure. An extra
    atom with the lowest B-factor of 1UYD leaves the range as it is, one with
    a B-factor of 0 widens it; the minimum used to be 0 in both cases."""
    lowest = min(float(line[60:66]) for line in protein())
    assert lowest > 5.0
    same_range = pockets(tmp_path, "same", protein() + [far_atom(9000, "FE", "FE", 0.0, lowest)])
    wider_range = pockets(tmp_path, "wider", protein() + [far_atom(9000, "FE", "FE", 0.0, 0.0)])
    assert same_range == pockets(tmp_path, "ref", protein())
    assert wider_range != same_range
