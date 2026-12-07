"""Issue #211: atoms were identified by their PDB serial number, which is not
unique (*****, hybrid-36, wrapped or per-chain numbering), so pockets lost
atoms."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")
RECORDS = ("ATOM", "HETATM")


def run(tmp_path, name, lines):
    """Run fpocket; return the pocket descriptions and, for each pocket, its
    atom lines without the serial number."""
    (tmp_path / (name + ".pdb")).write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", name + ".pdb"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    out = tmp_path / (name + "_out")
    with open(out / (name + "_info.txt")) as f:
        info = [line for line in f if "olume" not in line]
    pocket_atoms = []
    while os.path.exists(out / "pockets" / ("pocket%d_atm.pdb" % (len(pocket_atoms) + 1))):
        with open(out / "pockets" / ("pocket%d_atm.pdb" % (len(pocket_atoms) + 1))) as f:
            pocket_atoms.append([line[11:] for line in f if line.startswith(RECORDS)])
    return info, pocket_atoms


def sample(name):
    with open(os.path.join(SAMPLE, name)) as f:
        return f.readlines()


def test_serial_numbers_all_the_same(tmp_path):
    lines = sample("1UYD.pdb")
    starred = [l[:6] + "*****" + l[11:] if l.startswith(RECORDS) else l for l in lines]
    expected_info, expected_atoms = run(tmp_path, "ref", lines)
    info, atoms = run(tmp_path, "starred", starred)
    assert len(expected_atoms[0]) == 84
    assert atoms == expected_atoms
    assert info == expected_info


def test_serial_numbers_restarting_in_each_chain(tmp_path):
    lines = sample("4URL.pdb")
    renumbered = []
    serial = 0
    for l in lines:
        if l.startswith(RECORDS):
            serial = serial + 1 if l[21] == "B" else 0
            if l[21] == "B":
                l = l[:6] + "%5d" % serial + l[11:]
        renumbered.append(l)
    expected_info, expected_atoms = run(tmp_path, "ref", lines)
    info, atoms = run(tmp_path, "renumbered", renumbered)
    assert atoms == expected_atoms
    assert info == expected_info
