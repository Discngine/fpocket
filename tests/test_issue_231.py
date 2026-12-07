"""Issue #231: one-character residue names of the kept-HETATM list ("U", "A",
...) were compared one byte past the end of the string and never matched."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def rename_ligand(line, extension):
    """Rename the HETATM residue PU8 of 1UYD to U, which is in the list."""
    if not line.startswith("HETATM") or "PU8" not in line:
        return line
    if extension == "pdb":
        return line[:17] + "  U" + line[20:]
    return line.replace("PU8", "U")


@pytest.mark.parametrize("extension", ["pdb", "cif"])
def test_one_letter_hetatm_residue_is_kept(tmp_path, extension):
    with open(os.path.join(SAMPLE, "1UYD." + extension)) as f:
        lines = [rename_ligand(line, extension) for line in f]
    (tmp_path / ("in." + extension)).write_text("".join(lines))
    result = subprocess.run([FPOCKET, "-f", "in." + extension], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    # A kept HETATM residue is part of the structure fpocket writes back.
    kept = 0
    with open(tmp_path / "in_out" / ("in_out." + extension)) as f:
        for line in f:
            if not line.startswith("HETATM"):
                continue
            residue = line[17:20].strip() if extension == "pdb" else line.split()[5]
            if residue == "U":
                kept += 1
    assert kept == 28
