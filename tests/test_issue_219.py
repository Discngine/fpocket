"""Issue #219: the generated PyMOL scripts never coloured pocket 1, addressed
a pocket that does not exist and failed without pockets; the VMD script for
mmCIF asked for a file type that VMD does not know.

Neither PyMOL nor VMD is available to the tests: the PyMOL script is executed
with a minimal stand-in for the pymol module, the VMD script is read."""
import os
import shutil
import subprocess
import sys
import types

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


@pytest.fixture(scope="module")
def out_dir(tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("issue219")
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "1UYD.pdb"), "-w", "b"],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    return tmp_path / "1UYD_out"


class FakeCmd:
    """Records the calls a .pml script makes; iterate() feeds the given resi."""

    def __init__(self, resi_of_spheres):
        self.resi = resi_of_spheres
        self.selected, self.coloured, self.shown = [], [], []

    def iterate(self, selection, expression):
        for resi in self.resi:
            exec(expression, {"stored": self.stored, "resi": resi})

    def select(self, name, selection):
        self.selected.append(name)

    def color(self, colour, selection):
        self.coloured.append((colour, selection))

    def show(self, representation, selection):
        self.shown.append(selection)

    def set(self, *args):
        pass


def run_pml(path, resi_of_spheres):
    """Execute the Python lines of a .pml script (PyMOL runs them as Python;
    'load' and 'hide' are PyMOL commands and are skipped)."""
    cmd = FakeCmd(resi_of_spheres)
    stored = types.SimpleNamespace()
    cmd.stored = stored
    scope = {"cmd": cmd, "stored": stored}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith(("#", "from pymol", "load ", "hide ")):
            continue
        exec(line, scope)
    return cmd


@pytest.mark.parametrize("script", ["1UYD.pml", "1UYD_cif.pml"])
def test_pymol_script_colours_every_pocket(out_dir, script):
    n_pockets = len([f for f in os.listdir(out_dir / "pockets") if f.endswith("_vert.pqr")])
    assert n_pockets > 1
    resi = [str(i) for i in range(1, n_pockets + 1) for _ in range(3)]
    cmd = run_pml(out_dir / script, resi)
    pockets = ["pocket%d" % i for i in range(1, n_pockets + 1)]
    assert cmd.selected == pockets
    assert [selection for _, selection in cmd.coloured] == pockets
    assert len({colour for colour, _ in cmd.coloured}) == n_pockets
    assert cmd.shown == pockets


@pytest.mark.parametrize("script", ["1UYD.pml", "1UYD_cif.pml"])
def test_pymol_script_without_pockets(out_dir, script):
    cmd = run_pml(out_dir / script, [])
    assert cmd.selected == [] and cmd.coloured == []


def test_vmd_script_file_types(out_dir):
    """VMD's mmCIF reader (pdbxplugin) is registered under the name pdbx."""
    assert "mol new 1UYD_out.cif type pdbx]" in open(out_dir / "1UYD_cif.tcl").read()
    assert "mol new 1UYD_out.pdb type pdb]" in open(out_dir / "1UYD.tcl").read()
