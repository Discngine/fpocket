"""Issue #233: the qhull scratch files were named from the process id only
($TMPDIR/qvoro_out_fpocket_<pid>.dat ...), so the names were predictable and
shared by processes with the same pid in different containers."""
import os
import shutil
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

OLD_NAMES = ("qvoro_in_fpocket_%d.dat", "qvoro_out_fpocket_%d.dat",
             "qhull_in_fpocket_%d.dat", "qhull_out_fpocket_%d.dat")


def run(tmp_path, scratch):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    return subprocess.Popen([FPOCKET, "-f", str(tmp_path / "1UYD.pdb")],
                            env=dict(os.environ, TMPDIR=str(scratch)),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def test_scratch_files_are_removed(tmp_path):
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    process = run(tmp_path, scratch)
    _, stderr = process.communicate(timeout=600)
    assert process.returncode == 0, stderr.decode(errors="replace")[-3000:]
    assert os.path.isfile(tmp_path / "1UYD_out" / "1UYD_info.txt")
    assert os.listdir(scratch) == []


def test_scratch_file_names_do_not_follow_the_pid(tmp_path):
    """Files left in TMPDIR under the names that the pid would give (here
    symbolic links to a file of the user, for every pid the run can get) must
    be neither followed nor removed."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    precious = tmp_path / "precious.txt"
    precious.write_text("do not overwrite\n")
    try:
        pid_max = int(open("/proc/sys/kernel/pid_max").read())
    except OSError:
        pid_max = 4194304
    planted = set()
    for offset in range(1, 30001):  # pids are given in sequence, far fewer are used meanwhile
        pid = (os.getpid() + offset) % pid_max
        for name in OLD_NAMES:
            os.symlink(str(precious), str(scratch / (name % pid)))
            planted.add(name % pid)

    process = run(tmp_path, scratch)
    _, stderr = process.communicate(timeout=600)
    assert process.returncode == 0, stderr.decode(errors="replace")[-3000:]
    old_names_of_run = {name % process.pid for name in OLD_NAMES}
    assert old_names_of_run <= planted, "the run got a pid outside the planted range"

    assert precious.read_text() == "do not overwrite\n"
    assert set(os.listdir(scratch)) == planted
