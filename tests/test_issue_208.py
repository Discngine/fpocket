"""Issue #208: only alternate locations blank or A (PDB), or blank, A or 1
(mmCIF) were kept, so residues with other identifiers vanished. Both readers
now keep the first alternate location seen for each atom."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")
RECORDS = ("ATOM", "HETATM")


def read_sample(extension):
    with open(os.path.join(SAMPLE, "1UYD." + extension)) as f:
        return f.readlines()


def run(tmp_path, name, extension, lines):
    """Run fpocket; return (atom name, residue name, residue number, x) of the
    atoms of the structure it writes back."""
    (tmp_path / (name + "." + extension)).write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", name + "." + extension], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    atoms = []
    with open(tmp_path / (name + "_out") / (name + "_out." + extension)) as f:
        for line in f:
            if not line.startswith(RECORDS):
                continue
            if extension == "pdb":
                atoms.append((line[12:16].strip(), line[17:20].strip(), int(line[22:26]),
                              float(line[30:38])))
            else:
                t = line.split()
                atoms.append((t[3], t[5], int(t[7]), float(t[9])))
    # without the pocket spheres
    return [a for a in atoms if a[1] != "STP"]


def set_altloc_pdb(line, altloc):
    return line[:16] + altloc + line[17:]


def set_altloc_cif(line, altloc):
    tokens = line.split()
    tokens[4] = altloc
    return " ".join(tokens) + "\n"


def rename_altlocs(extension):
    """1UYD with alternate locations A/B renamed B/C, and residue 100 given
    the alternate location 1."""
    lines = []
    for line in read_sample(extension):
        if line.startswith(RECORDS):
            if extension == "pdb":
                altloc, resnum = line[16], int(line[22:26])
                setter = set_altloc_pdb
            else:
                tokens = line.split()
                altloc, resnum = tokens[4], int(tokens[16])
                setter = set_altloc_cif
            if altloc in "AB":
                line = setter(line, {"A": "B", "B": "C"}[altloc])
            elif resnum == 100 and line.startswith("ATOM"):
                line = setter(line, "1")
        lines.append(line)
    return lines


@pytest.mark.parametrize("extension", ["pdb", "cif"])
def test_first_alternate_location_is_kept_whatever_its_name(tmp_path, extension):
    expected = run(tmp_path, "ref", extension, read_sample(extension))
    atoms = run(tmp_path, "alt", extension, rename_altlocs(extension))
    assert len(expected) == 1644
    assert atoms == expected


def test_pdb_and_mmcif_keep_the_same_atoms(tmp_path):
    pdb = run(tmp_path, "alt", "pdb", rename_altlocs("pdb"))
    cif = run(tmp_path, "altcif", "cif", rename_altlocs("cif"))
    assert pdb == cif


def test_alternate_residue_written_as_blocks(tmp_path):
    """Residue 100 written twice, conformer B then conformer A shifted by
    0.5 A: the first block is kept, the second is skipped atom by atom."""
    lines = []
    block = []
    for line in read_sample("pdb"):
        if line.startswith("ATOM") and int(line[22:26]) == 100:
            block.append(line)
            continue
        if block:
            lines += [set_altloc_pdb(l, "B") for l in block]
            lines += [set_altloc_pdb(l[:30] + "%8.3f" % (float(l[30:38]) + 0.5) + l[38:], "A")
                      for l in block]
            block = []
        lines.append(line)
    expected = run(tmp_path, "ref", "pdb", read_sample("pdb"))
    atoms = run(tmp_path, "blocks", "pdb", lines)
    assert atoms == expected


def test_two_residue_types_at_one_position(tmp_path):
    """Residue 100 followed by a different residue type with the same number
    as alternate B: only the first residue type is kept."""
    lines = []
    block = []
    for line in read_sample("pdb"):
        if line.startswith("ATOM") and int(line[22:26]) == 100:
            block.append(line)
            continue
        if block:
            lines += [set_altloc_pdb(l, "A") for l in block]
            lines += [set_altloc_pdb(l[:12] + (" XX " if i == 0 else l[12:16]) + l[16:17] + "UNK" + l[20:], "B")
                      for i, l in enumerate(block)]
            block = []
        lines.append(line)
    expected = run(tmp_path, "ref", "pdb", read_sample("pdb"))
    atoms = run(tmp_path, "hetero", "pdb", lines)
    assert atoms == expected
