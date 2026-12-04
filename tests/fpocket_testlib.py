"""Helpers shared by the fpocket regression tests.

Each run copies the input structure into a temporary directory and runs
fpocket there, with the same relative path (data/sample/<file>) as the
reference outputs were produced with, so a failed test leaves nothing in the
source tree. The comparisons are strict: fpocket must exit with status 0,
every reference file must be produced with the same number of lines, and no
unexpected file may appear. Lines mentioning the pocket volume are skipped,
because the volume is a Monte Carlo estimate that changes from run to run.
"""
import itertools
import os
import shlex
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")
REFERENCE = os.path.join(REPO, "tests", "reference_output")

# Files that fpocket writes but that have no reference copy.
UNCOMPARED_OUTPUTS = ("_info.json",)
# Visualisation scripts: identical whatever the parameters.
SCRIPTS = ("_PYMOL.sh", "_VMD.sh", ".tcl", ".pml")


def run_fpocket(tmp_path, input_name, params=""):
    """Run fpocket on data/sample/<input_name> inside tmp_path.

    Returns (output directory, completed process). Fails the test if fpocket
    does not exit with status 0 (e.g. a crash or a sanitizer report)."""
    sample_dir = os.path.join(str(tmp_path), "data", "sample")
    os.makedirs(sample_dir, exist_ok=True)
    shutil.copy(os.path.join(SAMPLE, input_name), sample_dir)
    args = [FPOCKET, "-f", "data/sample/" + input_name] + shlex.split(params)
    result = subprocess.run(args, cwd=str(tmp_path), capture_output=True, timeout=1200)
    assert result.returncode == 0, (
        "fpocket exited with status %d: %s\n%s"
        % (result.returncode, " ".join(args[1:]), result.stderr.decode(errors="replace")[-3000:]))
    code = os.path.splitext(input_name)[0]
    return os.path.join(sample_dir, code + "_out"), result


def relative_files(root):
    """All files below root, as paths relative to root."""
    found = set()
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            found.add(os.path.relpath(os.path.join(dirpath, name), root))
    return found


def differing_lines(test_file, reference_file):
    """Number of lines that differ, ignoring volume lines. A missing or extra
    line counts as a difference, so truncated output is detected."""
    with open(test_file, errors="replace") as f1, open(reference_file, errors="replace") as f2:
        n = 0
        for line1, line2 in itertools.zip_longest(f1, f2):
            if line1 is None or line2 is None:
                n += 1
            elif "olume" not in line1 and line1 != line2:
                n += 1
        return n


def assert_same_as_reference(out_dir, reference_dir):
    """Every reference file is produced and identical except for volume lines,
    and fpocket wrote no file that has no reference."""
    assert os.path.isdir(out_dir), "no output directory " + out_dir
    expected = relative_files(reference_dir)
    produced = {f for f in relative_files(out_dir) if not f.endswith(UNCOMPARED_OUTPUTS)}
    assert not expected - produced, "missing outputs: %s" % sorted(expected - produced)
    assert not produced - expected, "unexpected outputs: %s" % sorted(produced - expected)
    for name in sorted(expected):
        n = differing_lines(os.path.join(out_dir, name), os.path.join(reference_dir, name))
        assert n == 0, "%s: %d line(s) differ from the reference" % (name, n)


def assert_different_from_reference(out_dir, reference_dir, code):
    """With non-default parameters the results must change: every top-level
    result file differs from the reference, and so does every pocket file
    present in both runs."""
    assert os.path.isdir(out_dir), "no output directory " + out_dir
    for name in os.listdir(reference_dir):
        test_path = os.path.join(out_dir, name)
        ref_path = os.path.join(reference_dir, name)
        if os.path.isdir(ref_path):
            for pocket_file in os.listdir(ref_path):
                test_pocket = os.path.join(test_path, pocket_file)
                if os.path.exists(test_pocket):
                    assert differing_lines(test_pocket, os.path.join(ref_path, pocket_file)) > 0, \
                        "%s/%s is unchanged" % (name, pocket_file)
        elif name not in [code + s for s in SCRIPTS]:
            assert os.path.isfile(test_path), "missing output " + name
            assert differing_lines(test_path, ref_path) > 0, name + " is unchanged"
