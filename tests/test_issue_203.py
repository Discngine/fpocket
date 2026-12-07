"""Issue #203: mmCIF input took van der Waals radii from the molfile plugin
(Cl: 2.27) while PDB input uses fpocket's table (Cl: 1.75), so the same
structure scored differently. Atoms with an unknown type_symbol (D, X) got
the element "-1"."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, name):
    result = subprocess.run([FPOCKET, "-f", name], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return result


def info_lines(path):
    return [l for l in open(str(path)).readlines() if "olume" not in l]


def test_pdb_and_mmcif_give_the_same_descriptors(tmp_path):
    for ext in ("pdb", "cif"):
        d = tmp_path / ext
        d.mkdir()
        shutil.copy(os.path.join(SAMPLE, "1UYD." + ext), str(d))
        run(d, "1UYD." + ext)
    pdb = info_lines(tmp_path / "pdb" / "1UYD_out" / "1UYD_info.txt")
    cif = info_lines(tmp_path / "cif" / "1UYD_out" / "1UYD_info.txt")
    assert len(pdb) > 20
    # pocket 1 holds the chlorine of the ligand PU8: its SASA differed
    assert cif == pdb


def test_unknown_type_symbol_is_guessed(tmp_path):
    lines = open(os.path.join(SAMPLE, "1UYD.cif")).read().split("\n")
    changes = {
        # deuterium, as in neutron structures: read as hydrogen
        "ATOM   1    N  N   . GLU A 1 16  ?": "ATOM   1    D  D1  . GLU A 1 16  ?",
        # unknown element: guessed from the atom name, as for PDB files
        "ATOM   2    C  CA  . GLU A 1 16  ?": "ATOM   2    X  CA  . GLU A 1 16  ?",
    }
    done = 0
    for i, line in enumerate(lines):
        for old, new in changes.items():
            if line.startswith(old):
                lines[i] = new + line[len(old):]
                done += 1
    assert done == 2
    (tmp_path / "el.cif").write_text("\n".join(lines))

    result = run(tmp_path, "el.cif")
    # the deuterium is recognised as hydrogen; only the X atom needs a guess
    assert b"1 atom(s) without a known element symbol" in result.stderr
    atoms = [l.split() for l in (tmp_path / "el_out" / "el_out.cif").read_text().split("\n")
             if l.startswith("ATOM")]
    assert atoms[0][2:4] == ["H", "D1"]
    assert atoms[1][2:4] == ["C", "CA"]
    assert all(a[2] != "-1" for a in atoms)
