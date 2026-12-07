"""Issue #248: latent defects. Only two of them can be observed from outside:
the per-pocket mmCIF header and m_mkdir accepting a regular file as an
existing directory. The others (set_mol_barycenter_ptr, str_split,
swap_pockets, count_vert_neigh, add_missing_vvertices, the curChainName leak,
the missing stdlib.h include) are in unused code or have no visible effect
and are not tested."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def test_pocket_mmcif_header_is_one_text_field(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), tmp_path)
    result = subprocess.run([FPOCKET, "-f", "1UYD.cif"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    lines = open(tmp_path / "1UYD_out" / "pockets" / "pocket1_atm.cif").read().splitlines()
    assert lines[0] == "data_pocket1_atm"
    tag = lines.index("_struct.pdbx_descriptor")
    # the free text is one value between two lines starting with ';', not the
    # unquoted rows of a one-column loop_
    assert "loop_" not in lines[:tag]
    assert lines[tag + 1].startswith(";This is a mmcif format file")
    end = lines.index(";", tag + 2)
    text = lines[tag + 2:end]
    assert any("Pocket Score" in line for line in text)
    assert not any(line.startswith(";") for line in text)
    # the atoms follow in their own loop
    rest = [line for line in lines[end + 1:] if line.strip() and not line.startswith("#")]
    assert rest[0] == "loop_" and rest[1].startswith("_atom_site.")


def test_output_folder_name_taken_by_a_file(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    (tmp_path / "1UYD_out").write_text("not a directory\n")
    result = subprocess.run([FPOCKET, "-f", "1UYD.pdb"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 1
    assert b"Cannot create the output directory" in result.stderr
    assert b"could not be opened" not in result.stderr
