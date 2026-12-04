"""Regression tests of fpocket on mmCIF input against tests/reference_output."""
import os

import pytest

from fpocket_testlib import REFERENCE, assert_same_as_reference, run_fpocket


@pytest.mark.parametrize("cif_code", ['3VI4', '5RGF', '6TL9'])
def test_pdb_list_mmcif_equal(tmp_path, cif_code):
    out, _ = run_fpocket(tmp_path, cif_code + ".cif")
    assert_same_as_reference(out, os.path.join(REFERENCE, cif_code + "_out"))


def test_pdb_list_mmcif_both(tmp_path):
    """-w both: PDB and mmCIF output."""
    out, _ = run_fpocket(tmp_path, "6X3P.cif", "-w both")
    assert_same_as_reference(out, os.path.join(REFERENCE, "6X3P_out"))


def test_pdb_list_mmcif_plus_db(tmp_path):
    """-d: database output (pocket files and the descriptor table)."""
    out, _ = run_fpocket(tmp_path, "123abc.cif", "-d")
    assert_same_as_reference(out, os.path.join(REFERENCE, "123abc_out"))


def test_mmcif_ligand(tmp_path):
    """Chains C and D used as the ligand."""
    out, _ = run_fpocket(tmp_path, "1QNH.cif", "-a C,D")
    assert_same_as_reference(out, os.path.join(REFERENCE, "1QNH_out"))


def test_mmcif_db_stdout_long_chain_names(tmp_path):
    """-d stdout table must keep full, NUL-terminated chain names (issue #189).

    7z9t uses 3-character auth_asym_id values (AAA, BBB). name_chain_2 used to be
    copied with strncpy(..., 2) and was printed truncated and followed by
    uninitialised memory, which could add columns or split rows.
    """
    _, result = run_fpocket(tmp_path, "7z9t.cif", "-d")
    lines = [line for line in result.stdout.split(b"\n") if line]
    header = lines[0].split(b" ")
    rows = lines[1:]
    assert rows
    for row in rows:
        assert row.isascii(), row
        fields = row.split(b" ")
        assert len(fields) == len(header), row
        assert fields[-2] in (b"AAA", b"BBB"), row
        assert fields[-1] in (b"AAA", b"BBB"), row
