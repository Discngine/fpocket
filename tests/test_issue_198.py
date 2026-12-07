"""Issue #198: the residues of a pocket were de-duplicated by residue number
only, so A/391 and B/391 (or 52 and 52A) were counted as one residue in the
amino acid composition and in the residue based scores."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

AA = ["ala", "arg", "asn", "asp", "cys", "gln", "glu", "gly", "his", "ile",
      "leu", "lys", "met", "phe", "pro", "ser", "thr", "trp", "tyr", "val"]


def fpocket(tmp_path, *args):
    result = subprocess.run([FPOCKET, *args], cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return result.stdout.decode()


def composition_and_pocket_residues(tmp_path, name):
    """For each pocket: (number of residues in the amino acid columns of the
    -d table, set of (chain, number, insertion code, name) in its atom file)."""
    table = fpocket(tmp_path, "-f", name + ".pdb", "-d").splitlines()
    header = table[0].split()
    rows = [dict(zip(header, line.split())) for line in table[1:] if line.strip()]
    fpocket(tmp_path, "-f", name + ".pdb")
    pockets = []
    for row in rows:
        atm = tmp_path / (name + "_out") / "pockets" / ("pocket%s_atm.pdb" % row["cav_id"])
        residues = {(line[21], line[22:26], line[26], line[17:20])
                    for line in atm.read_text().splitlines() if line.startswith("ATOM")}
        pockets.append((sum(int(row[aa]) for aa in AA), residues))
    assert pockets
    return pockets


def test_residues_of_two_chains_with_the_same_number(tmp_path):
    with open(os.path.join(SAMPLE, "4URL.pdb")) as f:
        (tmp_path / "4URL.pdb").write_text(f.read())
    pockets = composition_and_pocket_residues(tmp_path, "4URL")
    # The test needs interface pockets with the same residue number in both chains.
    shared = [res for _, res in pockets
              if len({(number, icode) for _, number, icode, _ in res}) < len(res)]
    assert shared
    for n_composition, residues in pockets:
        assert n_composition == len(residues)


def test_residues_that_differ_by_insertion_code(tmp_path):
    """Every second residue of 1UYD renumbered as an insertion of the previous one."""
    lines = []
    with open(os.path.join(SAMPLE, "1UYD.pdb")) as f:
        for line in f:
            if line.startswith("ATOM") and int(line[22:26]) % 2 == 1:
                line = line[:22] + "%4dA" % (int(line[22:26]) - 1) + line[27:]
            lines.append(line)
    (tmp_path / "ins.pdb").write_text("".join(lines))
    for n_composition, residues in composition_and_pocket_residues(tmp_path, "ins"):
        assert n_composition == len(residues)
