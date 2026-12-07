"""Issue #200: any residue was scored as the amino acid that shares its first
letters (HEM as HIS, SF4 as SER, RNA "A" as ASN...), and residues that were
not scored still counted in the divisor of the mean residue scores."""
import os
import re
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

# Hydrophobicity scale of src/aa.c
HYDROPHOBICITY = {"ala": 41, "arg": -14, "asn": -28, "asp": -55, "cys": 49, "gln": -10,
                  "glu": -31, "gly": 0, "his": 8, "ile": 99, "leu": 97, "lys": -23,
                  "met": 74, "phe": 100, "pro": -46, "ser": -5, "thr": 13, "trp": 97,
                  "tyr": 63, "val": 76}


def fpocket(tmp_path, *args):
    result = subprocess.run([FPOCKET, *args], cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return result.stdout.decode()


def test_cofactor_is_not_scored_as_an_amino_acid(tmp_path):
    """1UYD with its ligand PU8 renamed HEM, a cofactor that fpocket keeps."""
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        text = f.read()
    assert "PU8" in text
    (tmp_path / "hem.pdb").write_text(text.replace("PU8", "HEM"))

    table = fpocket(tmp_path, "-f", "hem.pdb", "-d").splitlines()
    header = table[0].split()
    rows = [dict(zip(header, line.split())) for line in table[1:] if line.strip()]
    fpocket(tmp_path, "-f", "hem.pdb")

    with_hem = 0
    for row in rows:
        atm = tmp_path / "hem_out" / "pockets" / ("pocket%s_atm.pdb" % row["cav_id"])
        residues = {(line[21:27], line[17:20].strip().lower())
                    for line in atm.read_text().splitlines()
                    if line.startswith(("ATOM", "HETATM"))}
        names = [name for _, name in residues]
        with_hem += "hem" in names
        for aa in HYDROPHOBICITY:
            assert int(row[aa]) == names.count(aa), "pocket %s: %s" % (row["cav_id"], aa)
        scored = [HYDROPHOBICITY[name] for name in names if name in HYDROPHOBICITY]
        # The mean is taken over the amino acids, not over all the residues.
        assert float(row["hydrophobicity_score"]) == pytest.approx(sum(scored) / len(scored), abs=1e-3)
    assert with_hem, "the test needs a pocket lined by the cofactor"


def test_nucleotides_are_not_scored_as_amino_acids(tmp_path):
    """Residues named A, C, G (RNA) were counted as ASN, CYS, GLN: here the
    ALA, CYS and GLY of 1UYD carry these names."""
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        lines = f.readlines()
    rna = {"ALA": "  A", "CYS": "  C", "GLY": "  G"}
    out = []
    for line in lines:
        if line.startswith("ATOM") and line[17:20] in rna:
            line = line[:17] + rna[line[17:20]] + line[20:]
        out.append(line)
    (tmp_path / "rna.pdb").write_text("".join(out))
    table = fpocket(tmp_path, "-f", "rna.pdb", "-d").splitlines()
    header = table[0].split()
    rows = [dict(zip(header, line.split())) for line in table[1:] if line.strip()]
    fpocket(tmp_path, "-f", "rna.pdb")
    renamed = 0
    for row in rows:
        atm = tmp_path / "rna_out" / "pockets" / ("pocket%s_atm.pdb" % row["cav_id"])
        residues = {(line[21:27], line[17:20].strip().lower())
                    for line in atm.read_text().splitlines() if line.startswith("ATOM")}
        names = [name for _, name in residues]
        renamed += sum(names.count(n) for n in "acg")
        for aa in ("ala", "asn", "cys", "gln", "gly"):
            assert int(row[aa]) == names.count(aa), "pocket %s: %s" % (row["cav_id"], aa)
    assert renamed, "the test needs pockets lined by renamed residues"
