"""Regression tests of fpocket on PDB input against tests/reference_output."""
import os

import pytest

from fpocket_testlib import (REFERENCE, assert_different_from_reference,
                             assert_same_as_reference, run_fpocket)

PDB_LIST = ['1UYD', '3LKF', '1ATP', '4URL', '5WA6', '7TAA']


@pytest.mark.parametrize("pdb_code", PDB_LIST)
def test_pdb_list_equal(tmp_path, pdb_code):
    """Default parameters reproduce the reference results."""
    out, _ = run_fpocket(tmp_path, pdb_code + ".pdb")
    assert_same_as_reference(out, os.path.join(REFERENCE, pdb_code + "_out"))


@pytest.mark.parametrize("params", ["-m 2.8 -M 7.4",  # alpha sphere sizes
                                    "-e b -C c",      # clustering method
                                    "-D 3.6"])        # clustering distance
@pytest.mark.parametrize("pdb_code", PDB_LIST)
def test_pdb_list_different(tmp_path, pdb_code, params):
    """Non-default parameters change the results."""
    out, _ = run_fpocket(tmp_path, pdb_code + ".pdb", params)
    assert_different_from_reference(out, os.path.join(REFERENCE, pdb_code + "_out"), pdb_code)


@pytest.mark.parametrize("params", ["-c D", "--drop_chains D", "-k A,B,C,E"])
def test_drop_chain(tmp_path, params):
    """Dropping chain D, or keeping all the others, gives the same result."""
    out, _ = run_fpocket(tmp_path, "2P0R.pdb", params)
    assert_same_as_reference(out, os.path.join(REFERENCE, "2P0R_out"))


def test_explicit_pocket_detection(tmp_path):
    """Explicit pocket detection of the PU8 binding site."""
    out, _ = run_fpocket(tmp_path, "1UYD.pdb", "-r 1224:PU8:A")
    assert_same_as_reference(out, os.path.join(REFERENCE, "explicit", "1UYD_out"))


def test_chain_as_ligand(tmp_path):
    """Chain D used as the ligand."""
    out, _ = run_fpocket(tmp_path, "2P0R_mod.pdb", "-a D")
    assert_same_as_reference(out, os.path.join(REFERENCE, "2P0R_mod_out"))
