"""Issue #243: dpocket matched interface and pocket atoms without the chain,
so the symmetric site of the other chain counted as the ligand site."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DPOCKET = os.path.join(REPO, "bin", "dpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def test_symmetric_site_of_other_chain_is_not_the_ligand_site(tmp_path):
    # 4URL is a homodimer with one XAM ligand per chain: keep the one of chain A.
    with open(os.path.join(SAMPLE, "4URL.pdb")) as f:
        lines = [l for l in f
                 if not (l.startswith("HETATM") and l[17:20] == "XAM" and l[21] == "B")]
    assert any(l.startswith("HETATM") and l[17:20] == "XAM" for l in lines)
    (tmp_path / "dimer.pdb").write_text("".join(lines))
    (tmp_path / "list.txt").write_text("dimer.pdb\tXAM\n")

    result = subprocess.run([DPOCKET, "-f", "list.txt"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]

    def rows(name):
        table = [l.split() for l in open(tmp_path / name).read().splitlines()]
        return [dict(zip(table[0], r)) for r in table[1:]]

    binding = rows("dpout_fpocketp.txt")
    assert binding, "no pocket matches the ligand"
    # A pocket is reported as the binding site if it overlaps the interface
    # atoms (> 40 %) or lies within 4 A of the ligand. The pocket of chain B
    # is some 34 A away and shares no atom with the interface of chain A.
    for row in binding:
        assert float(row["PP-dst"]) < 15.0, row["PP-dst"]
    for row in rows("dpout_fpocketnp.txt"):
        assert float(row["overlap"]) <= 40.0
