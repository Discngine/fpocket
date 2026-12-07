"""Issue #201: PDB lines ending at column 76 gave every atom the element
"\\n", so radii were unknown and hydrogens were not recognised."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, name, transform):
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        # Protein only: element guessing for ligand atom names is issue #202.
        lines = [transform(line) if line.startswith("ATOM") else line
                 for line in f if not line.startswith("HETATM")]
    (tmp_path / (name + ".pdb")).write_text("".join(lines), newline="")
    result = subprocess.run([FPOCKET, "-f", name + ".pdb"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    out = tmp_path / (name + "_out")
    with open(out / (name + "_out.pdb")) as f:
        elements = [line[76:78].strip() for line in f if line.startswith("ATOM")]
    with open(out / (name + "_info.txt")) as f:
        info = [line for line in f if "olume" not in line]
    return elements, info


@pytest.mark.parametrize("transform", [
    lambda line: line[:76] + "\n",                 # ends after the segment identifier
    lambda line: line[:76] + "\r\n",               # the same with DOS line ends
    lambda line: line[:76] + " ?" + line[78:],     # element column is not an element
], ids=["76-columns", "76-columns-crlf", "bad-element"])
def test_element_is_guessed_when_the_column_is_missing(tmp_path, transform):
    """The protein atoms of 1UYD have unambiguous names, so guessing their
    element gives the same atoms and the same pockets as reading it."""
    expected_elements, expected_info = run(tmp_path, "full", lambda line: line)
    elements, info = run(tmp_path, "cut", transform)
    assert set(expected_elements) == {"C", "N", "O", "S"}
    assert elements == expected_elements
    assert [l.replace("cut", "full") for l in info] == expected_info
