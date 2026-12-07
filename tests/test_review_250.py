"""Defects found in the review of the 4.2.5 fixes (pull request #250)."""
import json
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(REPO, "bin")
SAMPLE = os.path.join(REPO, "data", "sample")
SNAPSHOTS = os.path.join(SAMPLE, "mdpocket")


def sample_lines(name="1UYD.pdb"):
    with open(os.path.join(SAMPLE, name)) as f:
        return f.readlines()


def fpocket(tmp_path, file_name, lines, *args):
    """Run fpocket on the given lines, return (process, output directory)."""
    (tmp_path / file_name).write_text("".join(lines))
    result = subprocess.run([os.path.join(BIN, "fpocket"), "-f", file_name, *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    return result, tmp_path / (file_name.rsplit(".", 1)[0] + "_out")


def info_without_volumes(out, name):
    with open(out / (name + "_info.txt")) as f:
        return [line for line in f if "olume" not in line]


def out_atoms(out, name):
    with open(out / (name + "_out.pdb")) as f:
        return [line for line in f if line.startswith(("ATOM", "HETATM"))
                and line[17:20] != "STP"]


# ----- mdpocket -a must not reach fpocket's own -a (chain as ligand) -----

def mdpocket(tmp_path, *args):
    shutil.copy(os.path.join(SNAPSHOTS, "2yex.pdb"), tmp_path)
    (tmp_path / "list.txt").write_text("2yex.pdb\n")
    result = subprocess.run([os.path.join(BIN, "mdpocket"), "-L", "list.txt", *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]


def test_mdpocket_a_followed_by_an_option_does_not_change_the_grids(tmp_path):
    mdpocket(tmp_path, "-o", "ref")
    mdpocket(tmp_path, "-a", "-o", "all")
    for suffix in ("_freq_iso_0_5.pdb", "_dens_iso_8.pdb", "_freq.dx", "_dens.dx"):
        assert (tmp_path / ("all" + suffix)).read_text() == (tmp_path / ("ref" + suffix)).read_text(), suffix
    assert (tmp_path / "2yex_out.pdb").exists()


# ----- any extension other than .cif is read as PDB -----

@pytest.mark.parametrize("extension", ["pdb1", "ent", "pdbqt", "PDB"])
def test_other_extensions_are_read_as_pdb(tmp_path, extension):
    lines = sample_lines()
    ref, ref_out = fpocket(tmp_path, "ref.pdb", lines)
    assert ref.returncode == 0
    result, out = fpocket(tmp_path, "other." + extension, lines)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    assert [l.replace("other", "ref") for l in info_without_volumes(out, "other")] \
        == info_without_volumes(ref_out, "ref")
    assert len(out_atoms(out, "other")) == len(out_atoms(ref_out, "ref"))


# ----- force field names of protonation states count as their amino acid -----

@pytest.mark.parametrize("parent,alias,sample", [
    ("HIS", "HIE", "1UYD.pdb"), ("HIS", "HID", "1UYD.pdb"), ("HIS", "HIP", "1UYD.pdb"),
    ("HIS", "HSD", "1UYD.pdb"), ("CYS", "CYX", "1ATP.pdb"), ("CYS", "CYM", "1ATP.pdb"),
    ("ASP", "ASH", "1UYD.pdb"), ("GLU", "GLH", "1UYD.pdb"), ("LYS", "LYN", "1UYD.pdb")])
def test_protonation_state_names_are_scored_as_their_parent(tmp_path, parent, alias, sample):
    lines = [l for l in sample_lines(sample) if l.startswith("ATOM")]
    assert any(l[17:20] == parent for l in lines)
    ref, ref_out = fpocket(tmp_path, "ref.pdb", lines)
    renamed = [l[:17] + alias + l[20:] if l[17:20] == parent else l for l in lines]
    result, out = fpocket(tmp_path, "alias.pdb", renamed)
    assert ref.returncode == 0 and result.returncode == 0
    assert [l.replace("alias", "ref") for l in info_without_volumes(out, "alias")] \
        == info_without_volumes(ref_out, "ref")


# ----- metals of polyatomic non-standard residues without element column -----

@pytest.mark.parametrize("atom_name,residue,element", [
    ("CU1 ", "CUA", "CU"),
    ("CU2 ", "CUA", "CU"),
    ("CO  ", "B12", "CO"),
    ("PT1 ", "CPT", "PT"),
    ("NI  ", "F43", "NI"),
    (" CU1", "LIG", "C"),    # one-letter element: column 14
    (" CO ", "LIG", "C"),
    ("CA  ", "MSE", "C"),    # left-aligned carbon alpha stays a carbon
    ("CO  ", "ALA", "C"),    # never in a standard residue
])
def test_metal_from_the_column_of_the_atom_name(tmp_path, atom_name, residue, element):
    lines = [l for l in sample_lines() if l.startswith("ATOM")]
    lines.append("ATOM   9000 %s %s Z 900     200.000 200.000 200.000  1.00 20.00\n"
                 % (atom_name, residue))
    result, out = fpocket(tmp_path, "metal.pdb", lines)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    found = [l[76:78].strip().upper() for l in out_atoms(out, "metal") if l[21] == "Z"]
    assert found == [element]


# ----- one conformer per residue -----

def test_atoms_of_a_second_conformer_only_are_not_mixed_in(tmp_path):
    """Residue 900: conformer A has C1 and C2, conformer B has C1, C2 and an
    oxygen O3 that A does not have. O3 must not be kept with A."""
    def atom(serial, name, alt, x):
        return ("ATOM  %5d %-4s%sLIG Z 900    %8.3f%8.3f%8.3f  0.50 20.00           %s  \n"
                % (serial, " " + name, alt, x, 200.0, 200.0, name[0]))
    lines = [l for l in sample_lines() if l.startswith("ATOM")]
    lines += [atom(9000, "N0", " ", 198.5),
              atom(9001, "C1", "A", 200.0), atom(9002, "C2", "A", 201.5),
              atom(9003, "C1", "B", 200.3), atom(9004, "C2", "B", 201.8),
              atom(9005, "O3", "B", 203.0)]
    result, out = fpocket(tmp_path, "conf.pdb", lines)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    kept = [(l[12:16].strip(), l[30:38].strip()) for l in out_atoms(out, "conf") if l[21] == "Z"]
    assert kept == [("N0", "198.500"), ("C1", "200.000"), ("C2", "201.500")]


# ----- minor findings -----

def test_json_keeps_the_keys_of_4_2_4(tmp_path):
    result, out = fpocket(tmp_path, "j.pdb", sample_lines())
    assert result.returncode == 0
    with open(out / "j_info.json") as f:
        text = f.read()
    data = json.loads(text)
    assert '"flexibility"' in text and '"normalized_flexibility"' in text
    assert '"center_of_mass_alpha_sphere_max_dist"' in text
    assert '"alpha_sphere_max_pair_dist"' in text
    assert data


@pytest.mark.parametrize("value,ok", [("0", True), ("4", True), ("5", False), ("50", False), ("-1", False)])
def test_min_apolar_neighbours_range(tmp_path, value, ok):
    result, _ = fpocket(tmp_path, "a.pdb", sample_lines(), "-A", value)
    assert (result.returncode == 0) == ok
    if not ok:
        assert b"between 0 and 4" in result.stderr + result.stdout


def test_tpocket_statistics_without_any_valid_set(tmp_path):
    (tmp_path / "list.txt").write_text("missing_apo.pdb\tmissing_holo.pdb\tLIG\n")
    subprocess.run([os.path.join(BIN, "tpocket"), "-L", "list.txt"],
                   cwd=str(tmp_path), capture_output=True, timeout=600)
    for path in tmp_path.iterdir():
        if path.is_file() and path.name != "list.txt":
            assert "nan" not in path.read_text().lower(), path.name
