"""Issue #237: in the mdpocket grids the grid point nearest to an alpha sphere
was incremented once per pocket (for its last sphere only) instead of once
per sphere, and the neighbouring grid points several times per sphere."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
MDPOCKET = os.path.join(REPO, "bin", "mdpocket")
SNAPSHOT = os.path.join(REPO, "data", "sample", "mdpocket", "2yex.pdb")


def grid_values(path):
    values = []
    with open(path) as f:
        for line in f:
            if line[0].isdigit() or line[0] == "-":
                values += [float(v) for v in line.split()]
    return values


def test_each_alpha_sphere_counted_once_per_grid_point(tmp_path):
    shutil.copy(SNAPSHOT, tmp_path)
    (tmp_path / "list.txt").write_text("2yex.pdb\n")
    for args in ([MDPOCKET, "--pdb_list", "list.txt"], [FPOCKET, "-f", "2yex.pdb"]):
        result = subprocess.run(args, cwd=str(tmp_path), capture_output=True, timeout=600)
        assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    # Alpha spheres of all the pockets of this snapshot, as fpocket writes them
    with open(tmp_path / "2yex_out" / "2yex_out.pdb") as f:
        n_spheres = sum(1 for line in f if line.startswith("HETATM") and line[17:20] == "STP")
    assert n_spheres > 100

    # Density grid of one snapshot: the number of alpha sphere centres in the
    # 2 A cube around each grid point. With a 1 A grid a centre lies in the
    # cube of the 8 grid points around it (the nearest one and 7 neighbours),
    # so that each sphere adds exactly 8 to the grid.
    dens = grid_values(tmp_path / "mdpout_dens_grid.dx")
    assert all(v == int(v) for v in dens)
    assert sum(dens) == 8 * n_spheres

    # Frequency grid of one snapshot: 1 where a pocket is, 0 elsewhere; it
    # reaches at least as far as the density grid.
    freq = grid_values(tmp_path / "mdpout_freq_grid.dx")
    assert len(freq) == len(dens)
    assert set(freq) == {0.0, 1.0}
    assert all(f == 1.0 for f, d in zip(freq, dens) if d > 0)
