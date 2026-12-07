"""Issue #222: mmCIF ATOM records with alternate location '1' were filled by
read_mmcif but not counted by open_mmcif, overflowing the atom array."""
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")


def test_mmcif_numeric_altloc_is_counted(tmp_path):
    lines = open(os.path.join(SAMPLE, "1UYD.cif")).read().split("\n")
    renamed = 0
    for i, line in enumerate(lines):
        # ILE 203 CD1 is the only atom of 1UYD with alternate locations A and B
        if line.startswith("ATOM") and " CD1 A ILE A 1 203 " in line:
            lines[i] = line.replace(" CD1 A ILE ", " CD1 1 ILE ")
            renamed += 1
        elif line.startswith("ATOM") and " CD1 B ILE A 1 203 " in line:
            lines[i] = line.replace(" CD1 B ILE ", " CD1 2 ILE ")
            renamed += 1
    assert renamed == 2
    (tmp_path / "altloc.cif").write_text("\n".join(lines))

    result = subprocess.run([FPOCKET, "-f", "altloc.cif"], cwd=str(tmp_path),
                            capture_output=True, timeout=600)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]

    # the first alternate location (and only that one) is kept
    out = (tmp_path / "altloc_out" / "altloc_out.cif").read_text()
    cd1 = [l for l in out.split("\n") if " CD1 " in l and " ILE " in l and " 203 " in l]
    assert len(cd1) == 1, cd1
    assert "20.395" in cd1[0]
