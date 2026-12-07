"""Issue #226: more than 20 chains in -a, -c or -k overflowed the chain arrays."""
import os
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPOCKET = os.path.join(REPO, "bin", "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")
MAX_CHAINS = 20  # M_MAX_CHAINS_DELETE


def run(tmp_path, *args):
    shutil.copy(os.path.join(SAMPLE, "1UYD.pdb"), tmp_path)
    return subprocess.run([FPOCKET, "-f", "1UYD.pdb", *args], cwd=str(tmp_path),
                          capture_output=True, timeout=600)


def chains(n):
    """n chain names, the real chain of 1UYD (A) first."""
    return ",".join(["A"] + ["c%d" % i for i in range(1, n)])


@pytest.mark.parametrize("option", ["-a", "-c", "-k",
                                    "--chain_as_ligand", "--drop_chains", "--keep_chains"])
@pytest.mark.parametrize("n", [MAX_CHAINS + 1, 47])
def test_too_many_chains_is_an_error(tmp_path, option, n):
    result = run(tmp_path, option, chains(n))
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert b"! Too many chains" in result.stderr
    assert not (tmp_path / "1UYD_out").exists()


def test_maximum_number_of_chains_is_accepted(tmp_path):
    result = run(tmp_path, "-k", chains(MAX_CHAINS))
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert (tmp_path / "1UYD_out" / "1UYD_info.txt").stat().st_size > 0
