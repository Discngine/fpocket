"""Issue #202: the element guessed from the atom name, when the element column
is missing, was wrong for non-standard residues, ligands and DNA."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

# record, atom name (columns 13-16), residue name, expected element
CASES = [
    ("ATOM", " CA ", "CYX", "C"),     # was calcium
    ("ATOM", " CB ", "CYX", "C"),     # was unknown
    ("ATOM", " SG ", "CYX", "S"),     # was seaborgium
    ("ATOM", " HB2", "CYX", "H"),     # was "HB", a heavy atom
    ("ATOM", "1HB ", "ALA", "H"),
    ("ATOM", " D  ", "ALA", "H"),     # deuterium
    ("ATOM", " NZ ", "LYN", "N"),
    ("HETATM", " CA ", "MSE", "C"),   # was calcium
    ("HETATM", " CE ", "MSE", "C"),   # was cerium
    ("HETATM", "SE  ", "MSE", "SE"),
    ("HETATM", " NA ", "HEM", "N"),   # was sodium
    ("HETATM", " CHA", "HEM", "C"),
    ("HETATM", " C12", "HEM", "C"),   # was "C1"
    ("HETATM", "HHA ", "HEM", "H"),
    ("HETATM", "FE  ", "HEM", "FE"),
    ("HETATM", "CL1 ", "HEM", "CL"),
    ("HETATM", "BR1 ", "HEM", "BR"),
    ("HETATM", " F1 ", "HEM", "F"),
    ("HETATM", "ZN  ", " ZN", "ZN"),
    ("HETATM", "FE  ", "FE2", "FE"),
    ("ATOM", " OP1", " DA", "O"),     # was "OP"
    ("ATOM", " P  ", " DA", "P"),
    ("ATOM", " C5'", " DG", "C"),
    ("ATOM", "H5''", " DT", "H"),
]


def run(tmp_path, name, lines):
    (tmp_path / (name + ".pdb")).write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", name + ".pdb"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    out = tmp_path / (name + "_out")
    with open(out / (name + "_out.pdb")) as f:
        atoms = [line for line in f if line.startswith(("ATOM", "HETATM"))]
    with open(out / (name + "_info.txt")) as f:
        info = [line.replace(name, "") for line in f if "olume" not in line]
    return atoms, info


def sample_lines():
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        return f.readlines()


def test_guessed_elements(tmp_path):
    """Atoms without element column, appended far away from 1UYD."""
    lines = [l for l in sample_lines() if l.startswith("ATOM")]
    for i, (record, atom_name, residue, _) in enumerate(CASES):
        lines.append("%-6s%5d %s %s Z%4d    %8.3f%8.3f%8.3f  1.00 20.00\n"
                     % (record, 9000 + i, atom_name, residue, 900 + i,
                        200.0 + 4.0 * i, 200.0, 200.0))
    atoms, _ = run(tmp_path, "guess", lines)
    found = [(l[12:16].strip(), l[17:20].strip(), l[76:78].strip().upper())
             for l in atoms if l[21] == "Z"]
    expected = [(atom_name.strip(), residue.strip(), element)
                for _, atom_name, residue, element in CASES]
    assert found == expected


def test_deuterium_in_element_column_is_hydrogen(tmp_path):
    lines = [l for l in sample_lines() if l.startswith("ATOM")]
    lines.append("ATOM   9000  D   ALA Z 900     200.000 200.000 200.000  1.00 20.00           D  \n")
    atoms, _ = run(tmp_path, "deut", lines)
    assert [l[76:78].strip() for l in atoms if l[21] == "Z"] == ["H"]


def test_deuterium_in_mmcif_is_hydrogen(tmp_path):
    with open(os.path.join(SAMPLE, "1UYD.cif")) as f:
        lines = f.readlines()
    second_atom = [i for i, l in enumerate(lines) if l.startswith("ATOM")][1]
    assert " C  CA " in lines[second_atom]
    lines[second_atom] = lines[second_atom].replace(" C  CA ", " D  D1 ")
    (tmp_path / "deut.cif").write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", "deut.cif"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    with open(tmp_path / "deut_out" / "deut_out.cif") as f:
        atom = [l.split() for l in f if l.startswith("ATOM")][1]
    assert atom[2:4] == ["H", "D1"]


def test_1uyd_without_element_column(tmp_path):
    """1UYD and its ligand give the same pockets when the lines stop after
    the B-factor (66 columns) as with the element column."""
    full = sample_lines()
    cut = [l[:66] + "\n" if l.startswith(("ATOM", "HETATM")) else l for l in full]
    expected_atoms, expected_info = run(tmp_path, "full", full)
    atoms, info = run(tmp_path, "cut", cut)
    assert [l[76:78] for l in atoms] == [l[76:78] for l in expected_atoms]
    assert info == expected_info
