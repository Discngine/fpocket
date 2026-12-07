"""Issue #199: num_res_chain_1/2 of the -d table was the last minus the first
residue number of the chain (ligand included), not a number of residues."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def db_rows(tmp_path, filename):
    """Rows of the fpocket -d table, as {column: value} dicts."""
    result = subprocess.run([FPOCKET, "-f", filename, "-d"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    lines = result.stdout.decode().splitlines()
    header = lines[0].split()
    rows = [dict(zip(header, line.split())) for line in lines[1:] if line.strip()]
    assert rows
    return rows


def protein_residues(pdb_lines):
    """Distinct (chain, residue number, insertion code) of the ATOM records."""
    return {line[21:27] for line in pdb_lines if line.startswith("ATOM")}


def test_num_res_chain_is_a_residue_count(tmp_path):
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        lines = f.readlines()
    n_res = len(protein_residues(lines))
    assert n_res == 209
    (tmp_path / "1UYD.pdb").write_text("".join(lines))
    for row in db_rows(tmp_path, "1UYD.pdb"):
        # 1208 before the fix: PU8 1224 minus the first residue, 16
        assert int(row["num_res_chain_1"]) == n_res
        assert int(row["num_res_chain_2"]) == n_res


def test_num_res_chain_counts_insertion_codes(tmp_path):
    """Residue 17 renamed 16A is still a residue of its own."""
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        lines = f.readlines()
    changed = [line[:22] + "  16A" + line[27:]
               if line.startswith("ATOM") and line[22:27] == "  17 " else line
               for line in lines]
    assert changed != lines
    assert len(protein_residues(changed)) == 209
    (tmp_path / "ins.pdb").write_text("".join(changed))
    for row in db_rows(tmp_path, "ins.pdb"):
        assert int(row["num_res_chain_1"]) == 209


def test_num_res_chain_per_chain(tmp_path):
    """Each chain of a dimer gets its own count."""
    with open(os.path.join(SAMPLE, "4URL.pdb")) as f:
        lines = f.readlines()
    per_chain = {}
    for key in protein_residues(lines):
        per_chain[key[0]] = per_chain.get(key[0], 0) + 1
    (tmp_path / "4URL.pdb").write_text("".join(lines))
    rows = db_rows(tmp_path, "4URL.pdb")
    assert {row["name_chain_1"] for row in rows} == set(per_chain)
    for row in rows:
        assert int(row["num_res_chain_1"]) == per_chain[row["name_chain_1"]]
        assert int(row["num_res_chain_2"]) == per_chain[row["name_chain_2"]]
