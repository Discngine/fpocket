"""Issue #221: the mmCIF writer overflowed fixed buffers for residue numbers
>= 10000 or <= -1000 (and for atom ids >= 100000, which needs an input too
large for a test)."""
import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

AUTH_SEQ_ID = 16  # column of the _atom_site loop of 1UYD.cif


def shifted_cif(path, seq_shift):
    """Copy 1UYD.cif to path, shifting auth_seq_id."""
    with open(os.path.join(SAMPLE, "1UYD.cif")) as src, open(path, "w") as dst:
        for line in src:
            if line.startswith(("ATOM ", "HETATM ")):
                fields = line.split()
                fields[AUTH_SEQ_ID] = str(int(fields[AUTH_SEQ_ID]) + seq_shift)
                line = " ".join(fields) + "\n"
            dst.write(line)


@pytest.mark.parametrize("seq_shift", [10000, -1300])
def test_mmcif_output_with_large_residue_numbers(tmp_path, seq_shift):
    shifted_cif(tmp_path / "big.cif", seq_shift)
    result = subprocess.run([FPOCKET, "-f", str(tmp_path / "big.cif")],
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    rows = [line.split() for line in open(tmp_path / "big_out" / "big_out.cif")
            if line.startswith("ATOM ")]
    assert rows
    # first atom of 1UYD: GLU A 16; auth_seq_id is the second to last column
    assert rows[0][-2] == str(16 + seq_shift)
