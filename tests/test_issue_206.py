"""Issue #206: alpha sphere ids were not unique, so dpocket's explicit pocket
(alpha spheres within 4 A of the ligand, de-duplicated by id) lost spheres."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DPOCKET = os.path.join(REPO, "bin", "dpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

DIST_CRIT = 4.0  # M_VERT_LIG_NEIG_DIST, dpocket's default for the explicit pocket


def test_dpocket_explicit_pocket_keeps_all_spheres(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    (tmp_path / "list.txt").write_text("1UYD.pdb\tPU8\n")
    result = subprocess.run([DPOCKET, "-f", "list.txt"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    header, values = [line.split() for line in open(tmp_path / "dpout_explicitp.txt")][:2]
    nb_as = int(dict(zip(header, values))["nb_AS"])

    # Independent lower bound: the spheres of the pockets that fpocket found in
    # the same run are a subset of all alpha spheres, so those within the
    # distance criterion of a ligand atom must all be in the explicit pocket.
    ligand = [(float(l[30:38]), float(l[38:46]), float(l[46:54]))
              for l in open(tmp_path / "1UYD.pdb")
              if l.startswith("HETATM") and l[17:20] == "PU8"]
    spheres = [(float(l[30:38]), float(l[38:46]), float(l[46:54]))
               for l in open(tmp_path / "1UYD_out" / "1UYD_pockets.pqr")
               if l.startswith("ATOM")]
    assert ligand and spheres
    near = sum(1 for s in spheres
               if any(sum((a - b) ** 2 for a, b in zip(s, atom)) < (DIST_CRIT - 0.01) ** 2
                      for atom in ligand))
    assert near > 60  # the ligand site is a real pocket
    assert nb_as >= near
