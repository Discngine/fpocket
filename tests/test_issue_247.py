"""Issue #247 (and #159): dpocket and tpocket read every input with the PDB
reader, so an mmCIF file gave 'No ligand found'. They now choose the reader
from the file extension, like fpocket."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DPOCKET = os.path.join(REPO, "bin", "dpocket")
TPOCKET = os.path.join(REPO, "bin", "tpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, program, flag, rows):
    for name in ("1UYD.pdb", "1UYD.cif"):
        shutil.copy(os.path.join(SAMPLE, name), tmp_path)
    (tmp_path / "list.txt").write_text("".join("\t".join(r) + "\n" for r in rows))
    result = subprocess.run([program, flag, "list.txt"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    return result


def table(path):
    lines = [line.split() for line in open(path).read().splitlines()]
    return [dict(zip(lines[0], row)) for row in lines[1:]]


def test_dpocket_reads_mmcif(tmp_path):
    result = run(tmp_path, DPOCKET, "-f", [("1UYD.cif", "PU8"), ("1UYD.pdb", "PU8")])
    assert b"No ligand" not in result.stdout
    cif, pdb = table(tmp_path / "dpout_explicitp.txt")
    assert (cif["pdb"], pdb["pdb"]) == ("1UYD.cif", "1UYD.pdb")
    # same structure, same explicit pocket (the volumes are Monte Carlo estimates)
    for column in ("lig", "overlap", "nb_AS", "mean_as_ray", "hydrophobicity_score", "n_abpa"):
        assert cif[column] == pdb[column], column
    found = table(tmp_path / "dpout_fpocketp.txt")
    assert [r["pdb"] for r in found].count("1UYD.cif") == [r["pdb"] for r in found].count("1UYD.pdb") >= 1


def test_tpocket_reads_mmcif_for_apo_and_holo(tmp_path):
    run(tmp_path, TPOCKET, "-L", [("1UYD.pdb", "1UYD.pdb", "PU8"),
                                  ("1UYD.cif", "1UYD.cif", "PU8"),
                                  ("1UYD.pdb", "1UYD.cif", "PU8"),
                                  ("1UYD.cif", "1UYD.pdb", "PU8")])
    rows = table(tmp_path / "stats_p.txt")
    assert len(rows) == 4
    reference = rows[0]
    assert int(reference["NB_PCK"]) > 0
    for row in rows[1:]:
        for column in ("NB_PCK", "CRIT1", "CRIT2", "CRIT3", "POS1", "POS2", "POS3", "POS6", "LIGMASS", "NATM3"):
            assert row[column] == reference[column], (row["APO"], row["COMPLEXE"], column)
