"""Issue #241: mdpocket trajectory characterization wrote ENDMDL without
MODEL, and the dx header printed the -m value without decimals.

The third part of the issue (grid extent computed with `if (min) else if
(max)`) only shows when the first alpha sphere of the first snapshot has the
largest x, y or z of all: there is no input here that guarantees it, so it has
no test."""
import os
import struct
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOT = os.path.join(REPO, "data", "sample", "mdpocket", "2yex.pdb")
N_FRAMES = 3


def write_inputs(tmp_path):
    """top.pdb with the protein atoms of 2yex and a 3-frame traj.dcd."""
    atoms = [line for line in open(SNAPSHOT) if line.startswith("ATOM") and line[16] == " "]
    (tmp_path / "top.pdb").write_text("".join(atoms) + "END\n")
    xyz = [(float(l[30:38]), float(l[38:46]), float(l[46:54])) for l in atoms]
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
    result = subprocess.run([MDPOCKET, "--trajectory_file", "traj.dcd", "--trajectory_format", "dcd",
                             "-f", "top.pdb", *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]


def test_trajectory_characterization_models_and_dx_header(tmp_path):
    write_inputs(tmp_path)
    run_mdpocket(tmp_path, "-m", "3.25")
    for name in ("mdpout_dens_grid.dx", "mdpout_freq_grid.dx"):
        header = (tmp_path / name).read_text().split("object 1")[0]
        assert "-m 3.25 (min alpha sphere size)" in header

    write_selected_pocket(tmp_path / "mdpout_dens_grid.dx", tmp_path / "pocket.pdb")
    run_mdpocket(tmp_path, "--selected_pocket", "pocket.pdb")

    # Each frame is one MODEL ... ENDMDL block, numbered like the models of
    # mdpout_mdpocket_atoms.pdb and like the --pdb_list mode (from 0).
    records = [line.split() for line in (tmp_path / "mdpout_mdpocket.pdb").read_text().splitlines()
               if line.startswith(("MODEL", "ENDMDL"))]
    expected = []
    for frame in range(N_FRAMES):
        expected += [["MODEL", str(frame)], ["ENDMDL"]]
    assert records == expected
    atom_models = [line.split() for line in (tmp_path / "mdpout_mdpocket_atoms.pdb").read_text().splitlines()
                   if line.startswith("MODEL")]
    assert atom_models == expected[::2]
    assert (tmp_path / "mdpout_mdpocket.pdb").read_text().count("\nATOM") > 0
