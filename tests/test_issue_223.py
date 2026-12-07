"""Issue #223: an mmCIF atom name longer than 4 characters overflowed
s_atm.name (5 bytes). mmCIF does not limit the length of atom names: they are
now kept (up to the 15 characters of the molfile plugin), and only cut in PDB
output, which has 4 columns for them."""
import glob
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

WARNING = b"atom names longer than 4 characters are truncated in PDB output"


def fpocket(cwd, *args):
    result = subprocess.run([FPOCKET, *args], cwd=str(cwd), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return result


def pocket1_atoms(tmp_path):
    """(atom name, residue number) of two atoms of pocket 1 of 1UYD.cif, from
    different residues."""
    base = tmp_path / "base"
    base.mkdir()
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), str(base))
    fpocket(base, "-f", "1UYD.cif")
    atoms = [l.split() for l in open(str(base / "1UYD_out" / "pockets" / "pocket1_atm.cif"))
             if l.startswith("ATOM")]
    first = (atoms[0][3], atoms[0][14])
    second = next((a[3], a[14]) for a in atoms if a[14] != first[1])
    return first, second


def write_renamed(tmp_path, atom_name, hetatm_name):
    """long.cif: 1UYD.cif with one atom of pocket 1 renamed atom_name, and one
    atom of another residue of pocket 1 renamed hetatm_name, that residue
    being turned into HETATM records (a standard residue: fpocket keeps it)."""
    (atom, atom_res), (het, het_res) = pocket1_atoms(tmp_path)
    out = []
    renamed = 0
    for line in open(os.path.join(SAMPLE, "1UYD.cif")).read().split("\n"):
        fields = line.split()
        if line.startswith("ATOM") and len(fields) == 21:
            # label_atom_id is field 3, auth_seq_id 16, auth_atom_id 19
            if fields[16] == atom_res and fields[3] == atom:
                fields[3] = fields[19] = atom_name
                renamed += 1
            elif fields[16] == het_res:
                fields[0] = "HETATM"
                if fields[3] == het:
                    fields[3] = fields[19] = hetatm_name
                    renamed += 1
            line = " ".join(fields)
        out.append(line)
    assert renamed == 2
    (tmp_path / "long.cif").write_text("\n".join(out))


def names_in(path, record):
    return [l.split()[3] for l in open(path) if l.startswith(record)]


def pocket_names(tmp_path, record):
    names = []
    for path in glob.glob(str(tmp_path / "long_out" / "pockets" / "pocket*_atm.cif")):
        names += names_in(path, record)
    return names


@pytest.mark.parametrize("atom_name, hetatm_name", [("CA123", "C19XYZ"),
                                                    ("ABCDEFGHIJKLMNO", "ONMLKJIHGFEDCBA")])
def test_long_atom_names_are_kept_in_mmcif_output(tmp_path, atom_name, hetatm_name):
    """5, 6 and 15 characters (the longest name the molfile plugin holds)."""
    write_renamed(tmp_path, atom_name, hetatm_name)
    result = fpocket(tmp_path, "-f", "long.cif")
    assert WARNING not in result.stderr  # no PDB output here

    out_cif = str(tmp_path / "long_out" / "long_out.cif")
    assert atom_name in names_in(out_cif, "ATOM")
    assert hetatm_name in names_in(out_cif, "HETATM")
    assert atom_name in pocket_names(tmp_path, "ATOM")
    assert hetatm_name in pocket_names(tmp_path, "HETATM")


def test_long_atom_names_are_cut_in_pdb_output(tmp_path):
    write_renamed(tmp_path, "CA123", "C19XYZ")
    result = fpocket(tmp_path, "-f", "long.cif", "-w", "b")
    assert result.stderr.count(WARNING) == 1
    assert b"-w m" in result.stderr

    # mmCIF output: full names
    assert "CA123" in names_in(str(tmp_path / "long_out" / "long_out.cif"), "ATOM")
    assert "C19XYZ" in pocket_names(tmp_path, "HETATM")

    # PDB output: first 4 characters, and every column in its place
    pdb_files = [str(tmp_path / "long_out" / "long_out.pdb")]
    pdb_files += glob.glob(str(tmp_path / "long_out" / "pockets" / "pocket*_atm.pdb"))
    assert len(pdb_files) > 1
    for i, path in enumerate(pdb_files):
        lines = [l.rstrip("\n") for l in open(path) if l.startswith(("ATOM", "HETATM"))]
        lengths = {len(l) for l in lines}
        assert len(lengths) == 1, (path, lengths)
        names = {l[12:16] for l in lines}
        if i == 0:
            assert "CA12" in names and "C19X" in names
        assert not any("CA123" in l or "C19XY" in l for l in lines)
        for l in lines:
            float(l[30:38]), float(l[38:46]), float(l[46:54])


@pytest.mark.parametrize("atom_name, hetatm_name", [("ABCDEFGHIJKLMNOP", "C1"),
                                                    ("C1", "TSRQPONMLKJIHGFEDCBA9876543210")])
def test_atom_name_longer_than_the_plugin_field(tmp_path, atom_name, hetatm_name):
    """16 characters or more: the molfile plugin would overflow its 16 byte
    field (it aborts). The file is refused with an error message instead."""
    write_renamed(tmp_path, atom_name, hetatm_name)
    result = subprocess.run([FPOCKET, "-f", "long.cif"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]
    assert "overflow" not in stderr and "Sanitizer" not in stderr, stderr[-3000:]
    long_name = max(atom_name, hetatm_name, key=len)
    assert "atom name '%s' is longer than 15 characters, which is not supported." % long_name in stderr


def test_quoted_atom_names_are_still_read(tmp_path):
    """The check for too long names understands quoted values ("O5'" in 7z9t)."""
    for name in ("7z9t.cif",):
        shutil.copy(os.path.join(SAMPLE, name), str(tmp_path))
        fpocket(tmp_path, "-f", name)
