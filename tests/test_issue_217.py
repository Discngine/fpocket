"""Issue #217: the PDB writer printed whole multi-character chain names and
shifted every following column; coordinates too large for the 8.3 format did
the same without a word."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

CARTN_X = 10  # column of the _atom_site loop of 1UYD.cif


def atom_lines(path):
    return [l.rstrip("\n") for l in open(path) if l.startswith(("ATOM", "HETATM"))]


def test_pdb_columns_with_long_chain_names(tmp_path):
    """7z9t has the chains AAA and BBB."""
    shutil.copy(os.path.join(SAMPLE, "7z9t.cif"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "7z9t.cif"), "-w", "b"],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert result.stderr.count(b"chain name") == 1, result.stderr  # one warning, not one per atom

    files = [tmp_path / "7z9t_out" / "7z9t_out.pdb",
             tmp_path / "7z9t_out" / "pockets" / "pocket1_atm.pdb"]
    for path in files:
        lines = atom_lines(path)
        assert lines
        for line in lines:
            assert len(line) == 80, line
            assert line[21] in "ABC" and line[20] == " ", line  # C: alpha spheres
            int(line[22:26])
            assert line[27:30] == "   " and line[34] == "." and line[42] == "." and line[50] == ".", line
            float(line[30:38]), float(line[38:46]), float(line[46:54])


def test_warning_for_coordinates_outside_pdb_format(tmp_path):
    """x shifted by -1100 A needs 9 characters."""
    with open(os.path.join(SAMPLE, "1UYD.cif")) as src, open(tmp_path / "far.cif", "w") as dst:
        for line in src:
            if line.startswith(("ATOM ", "HETATM ")):
                fields = line.split()
                fields[CARTN_X] = "%.3f" % (float(fields[CARTN_X]) - 1100.0)
                line = " ".join(fields) + "\n"
            dst.write(line)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "far.cif"), "-w", "b"],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert result.stderr.count(b"do not fit the PDB format") == 1, result.stderr

    # a structure that fits gives no such warning
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.pdb")],
                            capture_output=True, timeout=600)
    assert result.returncode == 0
    assert b"PDB format" not in result.stderr and b"chain name" not in result.stderr
