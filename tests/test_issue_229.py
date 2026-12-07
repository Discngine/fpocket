"""Issue #229: a missing topology file crashed read_topology, and the force
field parameters of a topology were reset when the structure was read
afterwards, so the energy grids (-x) saw no parameters."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def write_prmtop(path, natoms, atom_type="C", charge=-0.5, mass=12.01, radius=1.7):
    """A minimal Amber topology (no bonds) that the molfile parm7 plugin reads:
    natoms atoms of one type. No topology file exists in the repository."""
    def section(name, fmt, values, per_line, conv):
        out = ["%%FLAG %-74s" % name, "%%FORMAT(%s)" % fmt]
        for i in range(0, len(values), per_line):
            out.append("".join(conv(v) for v in values[i:i + per_line]))
        return out

    def integer(v):
        return "%8d" % v

    def real(v):
        return "%16.8E" % v

    def label(v):
        return "%-4s" % v

    pointers = [0] * 31
    pointers[0] = natoms   # NATOM
    pointers[1] = 1        # NTYPES
    pointers[11] = 1       # NRES
    pointers[18] = 1       # NATYP
    pointers[28] = natoms  # NMXRS
    lines = ["%VERSION  VERSION_STAMP = V0001.000  DATE = 01/01/00  00:00:00",
             "%%FLAG %-74s" % "TITLE", "%FORMAT(20a4)", "minimal topology"]
    lines += section("POINTERS", "10I8", pointers, 10, integer)
    lines += section("ATOM_NAME", "20a4", ["C%d" % (i % 100) for i in range(natoms)], 20, label)
    lines += section("CHARGE", "5E16.8", [charge * 18.2223] * natoms, 5, real)
    lines += section("ATOMIC_NUMBER", "10I8", [6] * natoms, 10, integer)
    lines += section("MASS", "5E16.8", [mass] * natoms, 5, real)
    lines += section("ATOM_TYPE_INDEX", "10I8", [1] * natoms, 10, integer)
    lines += section("NUMBER_EXCLUDED_ATOMS", "10I8", [1] * natoms, 10, integer)
    lines += section("NONBONDED_PARM_INDEX", "10I8", [1], 10, integer)
    lines += section("RESIDUE_LABEL", "20a4", ["MOL"], 20, label)
    lines += section("RESIDUE_POINTER", "10I8", [1], 10, integer)
    lines += section("AMBER_ATOM_TYPE", "20a4", [atom_type] * natoms, 20, label)
    lines += section("RADII", "5E16.8", [radius] * natoms, 5, real)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


def test_missing_topology_file_is_reported(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), str(tmp_path))
    result = subprocess.run([FPOCKET, "-f", "1UYD.pdb", "-y", "nonexist.prmtop"],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]
    assert "Sanitizer" not in stderr, stderr[-3000:]
    assert "! Topology file nonexist.prmtop could not be read." in stderr


def test_missing_structure_with_topology_is_reported(tmp_path):
    """read_topology was called even when the structure could not be opened."""
    write_prmtop(str(tmp_path / "top.prmtop"), 10)
    result = subprocess.run([FPOCKET, "-f", "nonexistent.pdb", "-y", "top.prmtop"],
                            cwd=str(tmp_path), capture_output=True, timeout=600)
    stderr = result.stderr.decode(errors="replace")
    assert result.returncode == 1, stderr[-3000:]
    assert "Sanitizer" not in stderr, stderr[-3000:]
    assert "! Structure reading failed!" in stderr


def test_topology_parameters_reach_the_energy_grids(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), str(tmp_path))
    natoms = sum(1 for line in open(os.path.join(SAMPLE, "1UYD.pdb"))
                 if line.startswith(("ATOM", "HETATM")))
    write_prmtop(str(tmp_path / "top.prmtop"), natoms)

    # -i 80: keep the two largest pockets only, the grids are slow to compute.
    # Without parameters, fpocket writes one line per atom and grid point on
    # stderr (gigabytes): stderr is read as a stream, and the run is stopped
    # at the first such line.
    with open(str(tmp_path / "stdout.txt"), "w") as stdout:
        process = subprocess.Popen([FPOCKET, "-f", "1UYD.pdb", "-x", "-y", "top.prmtop", "-i", "80"],
                                   cwd=str(tmp_path), stdout=stdout, stderr=subprocess.PIPE)
        errors = []
        for line in process.stderr:
            errors.append(line)
            if b"no well depth parameter found" in line or len(errors) > 1000:
                process.kill()
                break
        process.stderr.close()
        returncode = process.wait(timeout=1200)
    assert not any(b"no well depth parameter found" in e for e in errors), errors[-1]
    assert returncode == 0, b"".join(errors)[-3000:]
    assert b"Successfully read %d atoms" % natoms in (tmp_path / "stdout.txt").read_bytes()

    # the electrostatic grid of pocket 1 is not empty: all the charges are -0.5
    values = []
    for line in open(str(tmp_path / "1UYD_out" / "pockets" / "pocket_1_elec.dx")):
        fields = line.split()
        try:
            values += [float(v) for v in fields]
        except ValueError:
            pass  # header and footer lines
    assert any(v != 0.0 for v in values)
