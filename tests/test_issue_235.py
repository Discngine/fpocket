"""Issue #235: mdpocket went on after an atom-count mismatch between the
trajectory and the topology PDB (heap overflow, or coordinates given to the
wrong atoms)."""
import os
import struct
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOT = os.path.join(REPO, "data", "sample", "mdpocket", "2yex.pdb")
N_FRAMES = 2


def write_inputs(tmp_path, extra_atoms):
    """top.pdb with the protein atoms of 2yex, traj.dcd (CHARMM format, no
    unit cell) with extra_atoms more (or fewer) atoms. Returns both counts."""
    atoms = [line for line in open(SNAPSHOT) if line.startswith("ATOM") and line[16] == " "]
    (tmp_path / "top.pdb").write_text("".join(atoms) + "END\n")
    xyz = [(float(l[30:38]), float(l[38:46]), float(l[46:54])) for l in atoms]
    xyz = xyz + [(0.0, 0.0, 0.0)] * extra_atoms if extra_atoms >= 0 else xyz[:extra_atoms]
    n = len(xyz)
    icntrl = [0] * 20
    icntrl[0], icntrl[1], icntrl[2], icntrl[3], icntrl[19] = N_FRAMES, 1, 1, N_FRAMES, 24
    header = (b"CORD" + struct.pack("<9i", *icntrl[:9]) + struct.pack("<f", 1.0)
              + struct.pack("<10i", *icntrl[10:]))
    with open(tmp_path / "traj.dcd", "wb") as f:
        f.write(struct.pack("<i", 84) + header + struct.pack("<i", 84))
        f.write(struct.pack("<ii", 84, 1) + b"crafted".ljust(80) + struct.pack("<i", 84))
        f.write(struct.pack("<iii", 4, n, 4))
        for frame in range(N_FRAMES):
            for axis in range(3):
                values = [atom[axis] + 0.1 * frame for atom in xyz]
                f.write(struct.pack("<i", 4 * n) + struct.pack("<%df" % n, *values)
                        + struct.pack("<i", 4 * n))
    return len(atoms), n


def run_mdpocket(tmp_path, characterize):
    args = [MDPOCKET, "--trajectory_file", "traj.dcd", "--trajectory_format", "dcd", "-f", "top.pdb"]
    if characterize:
        # Any PDB works as the selected zone here.
        args += ["--selected_pocket", "top.pdb"]
    result = subprocess.run(args, cwd=str(tmp_path), capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert "Sanitizer" not in stderr and "runtime error" not in stderr, stderr[-3000:]
    return result, stderr


@pytest.mark.parametrize("characterize", [False, True])
@pytest.mark.parametrize("extra_atoms", [500, -500])
def test_atom_count_mismatch_is_an_error(tmp_path, extra_atoms, characterize):
    n_pdb, n_traj = write_inputs(tmp_path, extra_atoms)
    result, stderr = run_mdpocket(tmp_path, characterize)
    assert "! Number of atoms in topology and MD trajectory do not coincide : %d vs %d" % (n_traj, n_pdb) in stderr
    assert result.returncode == 1
    assert b"analysing snapshot" not in result.stdout


def test_matching_atom_count(tmp_path):
    write_inputs(tmp_path, 0)
    result, stderr = run_mdpocket(tmp_path, False)
    assert result.returncode == 0, stderr[-3000:]
    assert "do not coincide" not in stderr
    assert len((tmp_path / "time.txt").read_text().split()) == N_FRAMES
