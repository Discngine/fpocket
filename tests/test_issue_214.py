"""Issue #214: an mmCIF file without _atom_site.pdbx_PDB_model_num was
rejected ("contains no atoms"), because only model 1 was read while the
plugin reports model 0 when the column is absent."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def write_without_model_column(path, model=None):
    """Copy 1UYD.cif to path, dropping the model column (model=None) or
    setting it to the given number."""
    out = []
    n = 0
    for line in open(os.path.join(SAMPLE, "1UYD.cif")).read().split("\n"):
        if line.strip() == "_atom_site.pdbx_PDB_model_num" and model is None:
            continue
        if line.startswith(("ATOM ", "HETATM ")):
            fields = line.split()
            assert fields[-1] == "1"
            line = " ".join(fields[:-1] + ([] if model is None else [str(model)]))
            n += 1
        out.append(line)
    assert n > 1000
    with open(path, "w") as f:
        f.write("\n".join(out))


def run(tmp_path, name, *args):
    result = subprocess.run([FPOCKET, "-f", name, *args], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    code = os.path.splitext(name)[0]
    lines = open(os.path.join(str(tmp_path), code + "_out", code + "_info.txt")).readlines()
    return result, [l for l in lines if "olume" not in l]


def test_mmcif_without_model_column(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), str(tmp_path))
    _, expected = run(tmp_path, "1UYD.cif")
    assert len(expected) > 20

    write_without_model_column(str(tmp_path / "nomodel.cif"))
    result, info = run(tmp_path, "nomodel.cif")
    assert info == expected
    assert b"Warning: model" not in result.stderr

    # a single model that is not numbered 1 is read too
    write_without_model_column(str(tmp_path / "model7.cif"), model=7)
    _, info = run(tmp_path, "model7.cif")
    assert info == expected


def test_mmcif_missing_requested_model_warns(tmp_path):
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), str(tmp_path))
    result, info = run(tmp_path, "1UYD.cif", "-l", "3")
    assert b"! Warning: model 3 not found, reading model 1 instead." in result.stderr
    assert len(info) > 20
