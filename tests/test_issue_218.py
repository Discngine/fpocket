"""Issue #218: rows of the -d table lost their chain name columns when the
chain identifier of the structure is blank."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def test_db_table_with_blank_chain_id(tmp_path):
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        lines = [line[:21] + " " + line[22:] if line.startswith(("ATOM", "HETATM", "TER")) else line
                 for line in f]
    (tmp_path / "nochain.pdb").write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", "nochain.pdb", "-d"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    table = result.stdout.decode().splitlines()
    header = table[0].split()
    rows = [line.split() for line in table[1:] if line.strip()]
    assert rows
    for row in rows:
        assert len(row) == len(header), row
        named = dict(zip(header, row))
        assert named["name_chain_1"] == "-"
        assert named["name_chain_2"] == "-"
