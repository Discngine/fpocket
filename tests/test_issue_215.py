"""Issue #215: the occupancy and B-factor columns of the atoms fpocket writes
carried different quantities in PDB and in mmCIF, and the mmCIF atom loop had
no B-factor column. Both formats now write the ABPA probability as occupancy
and a0 as B-factor."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


@pytest.fixture(scope="module")
def out_dir(tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("issue215")
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.pdb"), "-w", "b"],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return tmp_path / "1UYD_out"


def read_pdb(path):
    """{atom serial: (occupancy, B-factor)} of the protein and ligand atoms."""
    return {int(l[6:11]): (float(l[54:60]), float(l[60:66]))
            for l in open(path) if l.startswith(("ATOM", "HETATM")) and l[17:20] != "STP"}


def read_cif(path):
    """Same from the _atom_site loop, using the column names of the file."""
    columns, atoms = [], {}
    for line in open(path):
        if line.startswith("_atom_site."):
            columns.append(line.strip()[len("_atom_site."):])
        elif line.startswith(("ATOM", "HETATM")):
            fields = line.split()
            assert len(fields) == len(columns), line
            row = dict(zip(columns, fields))
            if row["label_comp_id"] != "STP":
                atoms[int(row["id"])] = (float(row["occupancy"]), float(row["B_iso_or_equiv"]))
    assert columns.index("B_iso_or_equiv") == columns.index("occupancy") + 1
    return atoms


@pytest.mark.parametrize("name", ["1UYD_out", "pockets/pocket1_atm", "pockets/pocket2_atm"])
def test_same_occupancy_and_bfactor_in_pdb_and_mmcif(out_dir, name):
    pdb = read_pdb(str(out_dir / name) + ".pdb")
    cif = read_cif(str(out_dir / name) + ".cif")
    assert pdb and pdb == cif
    # the columns are not constant: pocket atoms carry a probability and a0
    assert any(occupancy > 0 for occupancy, _ in pdb.values())
    assert any(bfactor > 0 for _, bfactor in pdb.values())
    assert all(0 <= occupancy <= 1 for occupancy, _ in pdb.values())
