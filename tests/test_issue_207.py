"""Issue #207: alpha spheres in <name>_out.pdb / _out.cif had duplicate serial
numbers (duplicate _atom_site.id in mmCIF). Issue #120: the mmCIF output
labelled every sphere APOL."""
import collections
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run_both_formats(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.pdb"), "-w", "b"],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    out = tmp_path / "1UYD_out"
    pdb = [l for l in open(out / "1UYD_out.pdb") if l.startswith(("ATOM", "HETATM"))]
    cif = [l.split() for l in open(out / "1UYD_out.cif") if l.startswith(("ATOM", "HETATM"))]
    return pdb, cif


def test_sphere_serials_are_unique_and_follow_the_atoms(tmp_path):
    pdb, cif = run_both_formats(tmp_path)

    serials = [int(l[6:11]) for l in pdb]
    spheres = [int(l[6:11]) for l in pdb if l[17:20] == "STP"]
    atoms = [int(l[6:11]) for l in pdb if l[17:20] != "STP"]
    assert len(spheres) > 100
    assert len(set(serials)) == len(serials)
    assert spheres == list(range(max(atoms) + 1, max(atoms) + 1 + len(spheres)))

    ids = [int(row[1]) for row in cif]
    cif_spheres = [int(row[1]) for row in cif if row[5] == "STP"]
    assert len(cif_spheres) == len(spheres)
    assert len(set(ids)) == len(ids)
    assert cif_spheres == spheres


def test_mmcif_spheres_are_typed_like_pdb_spheres(tmp_path):
    pdb, cif = run_both_formats(tmp_path)
    pdb_types = [l[12:16].strip() for l in pdb if l[17:20] == "STP"]
    cif_types = [row[3] for row in cif if row[5] == "STP"]
    counts = collections.Counter(pdb_types)
    assert counts["POL"] > 0 and counts["APOL"] > 0
    assert cif_types == pdb_types
