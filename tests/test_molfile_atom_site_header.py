"""Issue #151: the mmCIF reader of the molfile plugin took any line containing
"_atom_site." for the start of the atom table. RCSB files list the changed
items of a revision in a _pdbx_audit_revision_item loop, with rows such as
"1 4 'Structure model' '_atom_site.auth_atom_id'", ahead of the atoms (e.g.
2PO6): the reader started there and found 31 atoms instead of 13298. Fixed in
molfile_plugin d28023b; the prebuilt library of every platform must have it."""
import os
import subprocess

from fpocket_testlib import FPOCKET, SAMPLE, differing_lines, relative_files

REVISION_ITEMS = """loop_
_pdbx_audit_revision_item.ordinal
_pdbx_audit_revision_item.revision_ordinal
_pdbx_audit_revision_item.data_content_type
_pdbx_audit_revision_item.item
1 4 'Structure model' '_atom_site.auth_atom_id'
2 4 'Structure model' '_atom_site.label_atom_id'
#
"""


def with_revision_items(lines):
    """Insert the revision loop just before the loop of the atom table."""
    start = lines.index("_atom_site.group_PDB \n")
    assert lines[start - 1] == "loop_\n"
    return lines[:start - 1] + [REVISION_ITEMS] + lines[start - 1:]


def run(directory, lines):
    """Run fpocket on in.cif made of lines; returns the output directory."""
    os.makedirs(directory)
    with open(os.path.join(directory, "in.cif"), "w") as f:
        f.writelines(lines)
    result = subprocess.run([FPOCKET, "-f", "in.cif"], cwd=directory,
                            capture_output=True, timeout=600)
    assert result.returncode == 0, (
        result.stdout.decode(errors="replace")[-3000:]
        + result.stderr.decode(errors="replace")[-3000:])
    return os.path.join(directory, "in_out")


def atom_count(out_dir):
    """Atoms of the structure fpocket writes back, pocket spheres excluded."""
    with open(os.path.join(out_dir, "in_out.cif")) as f:
        return sum(1 for line in f
                   if line.startswith(("ATOM", "HETATM")) and " STP " not in line)


def test_atom_site_in_the_middle_of_a_line_does_not_start_the_atoms(tmp_path):
    with open(os.path.join(SAMPLE, "1UYD.cif")) as f:
        lines = f.readlines()
    plain = run(str(tmp_path / "plain"), lines)
    modified = run(str(tmp_path / "modified"), with_revision_items(lines))

    assert atom_count(plain) > 1000
    assert atom_count(modified) == atom_count(plain)

    # Same pockets: same files, identical but for the Monte Carlo volumes.
    expected = relative_files(plain)
    assert len([f for f in expected if f.endswith("_atm.cif")]) > 0
    assert relative_files(modified) == expected
    for name in sorted(expected):
        n = differing_lines(os.path.join(modified, name), os.path.join(plain, name))
        assert n == 0, "%s: %d line(s) differ" % (name, n)
