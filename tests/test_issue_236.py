"""Issue #236: the mdpocket characterization added an alpha sphere to the
selected pocket once for every selected grid point within reach."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOTS = os.path.join(REPO, "data", "sample", "mdpocket")
NAMES = ("2yex.pdb", "3ot3.pdb")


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
    result = subprocess.run([MDPOCKET, "--pdb_list", "list.txt", *args],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]


def test_each_alpha_sphere_once_in_selected_pocket(tmp_path):
    for name in NAMES:
        shutil.copy(os.path.join(SNAPSHOTS, name), tmp_path)
    (tmp_path / "list.txt").write_text("".join(name + "\n" for name in NAMES))

    # Selected pocket: neighbouring grid points (1 A apart) of the density
    # map, so that most alpha spheres are within reach of several of them.
    run_mdpocket(tmp_path)
    write_selected_pocket(tmp_path / "mdpout_dens_grid.dx", tmp_path / "pocket.pdb")
    run_mdpocket(tmp_path, "--selected_pocket", "pocket.pdb")

    # Alpha spheres (position and radius) written for each snapshot
    models = []
    for line in (tmp_path / "mdpout_mdpocket.pdb").read_text().splitlines():
        if line.startswith("MODEL"):
            models.append([])
        elif line.startswith("ATOM"):
            models[-1].append(line[30:])
    assert len(models) == len(NAMES)

    table = [line.split() for line in (tmp_path / "mdpout_descriptors.txt").read_text().splitlines()]
    nb_as = [int(row[table[0].index("nb_AS")]) for row in table[1:]]
    assert len(nb_as) == len(NAMES)
    for spheres, n in zip(models, nb_as):
        assert len(spheres) > 10
        assert len(spheres) == len(set(spheres)), "alpha spheres written several times"
        assert n == len(spheres)
