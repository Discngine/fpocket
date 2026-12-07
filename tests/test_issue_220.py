"""Issue #220: -a on a PDB file overflowed the atom array, because rpdb_read
tested the chain of the previous line where rpdb_open tested the current one."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def test_chain_as_ligand_on_pdb(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1ATP.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", "1ATP.pdb", "-a", "I"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    # The explicit pocket is the only one, and it is made of chain E atoms
    # around the peptide (chain I), which is not part of the receptor.
    out = tmp_path / "1ATP_out"
    chains = set()
    with open(out / "pockets" / "pocket1_atm.pdb") as f:
        for line in f:
            if line.startswith(("ATOM", "HETATM")):
                chains.add(line[21])
    assert chains == {"E"}
    assert not (out / "pockets" / "pocket2_atm.pdb").exists()
