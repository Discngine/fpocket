"""Issue #234: in trajectory mode mdpocket counted the atoms of the topology
PDB without ligands and then read them with ligands (heap overflow)."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
# 1ATP has a kept HETATM group (SEP, TPO) and other non-water ones (ATP, MN).
TOPOLOGY = os.path.join(REPO, "data", "sample", "1ATP.pdb")
N_FRAMES = 2


def write_crd(pdb, crd):
    """Amber text trajectory (10F8.3 per line) with every atom mdpocket keeps:
    ATOM and non-water HETATM records. Returns the number of atoms."""
    coords = []
    with open(pdb) as f:
        for line in f:
            if line.startswith("ATOM") or (line.startswith("HETATM") and line[17:20] != "HOH"):
                if line[16] in " A":
                    coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    with open(crd, "w") as f:
        f.write("crafted from 1ATP\n")
        for frame in range(N_FRAMES):
            values = [c + 0.1 * frame for atom in coords for c in atom]
            for i in range(0, len(values), 10):
                f.write("".join("%8.3f" % v for v in values[i:i + 10]) + "\n")
    return len(coords)


def write_selected_pocket(dx, pocket, n=40):
    """Write the n grid points of highest density as the selected pocket."""
    values = []
    with open(dx) as f:
        for line in f:
            if line.startswith("object 1"):
                nx, ny, nz = (int(v) for v in line.split()[-3:])
            elif line.startswith("origin"):
                origin = [float(v) for v in line.split()[1:]]
            elif line[0].isdigit():
                values += [float(v) for v in line.split()]
    assert len(values) == nx * ny * nz
    best = sorted(range(len(values)), key=lambda i: -values[i])[:n]
    assert values[best[-1]] > 0
    with open(pocket, "w") as f:
        for i in best:
            x, y, z = i // (ny * nz), i // nz % ny, i % nz
            f.write("ATOM  %5d  C   PTH     1    %8.3f%8.3f%8.3f%6.2f%6.2f\n"
                    % (i % 100000, origin[0] + x, origin[1] + y, origin[2] + z, 0.0, 0.0))


def run_mdpocket(tmp_path, *args):
    result = subprocess.run([MDPOCKET, "--trajectory_file", "t.crd", "--trajectory_format", "crd",
                             "-f", "1ATP.pdb", *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert "Sanitizer" not in stderr and "runtime error" not in stderr, stderr[-3000:]
    assert result.returncode == 0, stderr[-3000:]


def test_trajectory_with_ligands_in_topology(tmp_path):
    shutil.copy(TOPOLOGY, tmp_path)
    natoms = write_crd(TOPOLOGY, tmp_path / "t.crd")
    assert natoms == 2967

    # Pocket exploration
    run_mdpocket(tmp_path)
    assert len((tmp_path / "time.txt").read_text().split()) == N_FRAMES

    # Pocket characterization
    write_selected_pocket(tmp_path / "mdpout_dens_grid.dx", tmp_path / "pocket.pdb")
    run_mdpocket(tmp_path, "--selected_pocket", "pocket.pdb")
    descriptors = (tmp_path / "mdpout_descriptors.txt").read_text().splitlines()
    assert len(descriptors) == 1 + N_FRAMES
