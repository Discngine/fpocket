"""Issue #245: dpocket/tpocket overflowed a stack buffer on ligand codes of 5
or more characters, and dpocket dereferenced NULL on an empty PDB file."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DPOCKET = os.path.join(REPO, "bin", "dpocket")
TPOCKET = os.path.join(REPO, "bin", "tpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def run(tmp_path, program, flag, rows):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    (tmp_path / "list.txt").write_text("".join("\t".join(r) + "\n" for r in rows))
    return subprocess.run([program, flag, "list.txt"], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


def data_rows(path):
    return [line.split() for line in open(path).read().splitlines()[1:]]


def test_dpocket_long_ligand_code_is_rejected(tmp_path):
    result = run(tmp_path, DPOCKET, "-f", [("1UYD.pdb", "PU8XX"), ("1UYD.pdb", "PU8")])
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    assert b"longer than 4 characters" in result.stderr
    # the valid row is still processed, the long code is not truncated to PU8X
    rows = data_rows(tmp_path / "dpout_explicitp.txt")
    assert [r[:2] for r in rows] == [["1UYD.pdb", "PU8"]]


def test_tpocket_long_ligand_code_is_rejected(tmp_path):
    result = run(tmp_path, TPOCKET, "-L",
                 [("1UYD.pdb", "1UYD.pdb", "PU8XX"), ("1UYD.pdb", "1UYD.pdb", "PU8")])
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    assert b"longer than 4 characters" in result.stderr
    assert b"1 files" in result.stdout


def test_dpocket_empty_pdb_does_not_stop_the_batch(tmp_path):
    (tmp_path / "empty.pdb").write_text("")
    result = run(tmp_path, DPOCKET, "-f", [("empty.pdb", "PU8"), ("1UYD.pdb", "PU8")])
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    assert b"empty.pdb could not be opened" in result.stdout
    rows = data_rows(tmp_path / "dpout_explicitp.txt")
    assert [r[:2] for r in rows] == [["1UYD.pdb", "PU8"]]
