"""Issue #205: -A and -F did not work, unknown options and invalid values were
accepted silently."""
import os
import re
import shutil
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(REPO, "bin")
FPOCKET = os.path.join(BIN, "fpocket")
SAMPLE = os.path.join(REPO, "data", "sample")

# A valid value for every option of the usage (None: the option is a flag).
VALUES = {"f": "1UYD.pdb", "F": "list.txt", "x": None, "d": None, "l": "1", "y": None,
          "r": "1224:PU8:A", "P": "138:-:A.139:-:A", "u": "2", "a": "B", "m": "3.2",
          "M": "6.4", "D": "2.5", "C": "a", "e": "b", "i": "20", "p": "0.1", "A": "2",
          "v": "500", "c": "B", "k": "A", "w": "both"}
# -y needs a topology file, -F replaces -f, -P excludes -r, -k replaces -c and
# -a needs a second chain: they are tested apart.
NOT_IN_COMMON_RUN = ("f", "F", "y", "P", "k", "a")


def run(tmp_path, program, *args):
    for name in ("1UYD.pdb", "1UYD.cif", "3LKF.pdb"):
        if not os.path.exists(os.path.join(str(tmp_path), name)):
            shutil.copy(os.path.join(SAMPLE, name), tmp_path)
    return subprocess.run([os.path.join(BIN, program), *args], cwd=str(tmp_path),
                          capture_output=True, timeout=1200)


def n_pockets(out_dir, code="1UYD"):
    with open(os.path.join(str(out_dir), code + "_info.txt")) as f:
        return sum(1 for line in f if line.startswith("Pocket"))


def assert_usage_error(result, message):
    assert result.returncode == 1, result.stderr.decode(errors="replace")[-3000:]
    assert message in result.stderr, result.stderr.decode(errors="replace")[-3000:]
    assert b"Mandatory parameters" in result.stdout  # the usage
    assert b"AddressSanitizer" not in result.stderr


def documented_options(tmp_path):
    """(letter, long name) of every option printed by the usage."""
    usage = run(tmp_path, "fpocket").stdout.decode()
    options = set(re.findall(r"-(\w) --(\w+)", usage))
    assert len(options) > 15
    return options


def test_every_documented_option_has_a_test_value(tmp_path):
    assert {letter for letter, _ in documented_options(tmp_path)} == set(VALUES)


@pytest.mark.parametrize("use_long", [False, True])
def test_documented_options_are_accepted(tmp_path, use_long):
    args = ["-f", "1UYD.pdb"]
    for letter, name in sorted(documented_options(tmp_path)):
        if letter in NOT_IN_COMMON_RUN:
            continue
        args.append("--" + name if use_long else "-" + letter)
        if VALUES[letter] is not None:
            args.append(VALUES[letter])
    result = run(tmp_path, "fpocket", *args)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Mandatory parameters" not in result.stdout


@pytest.mark.parametrize("args", [["-P", VALUES["P"], "-u", "1"],
                                  ["--custom_pocket", VALUES["P"], "--min_n_explicit_pocket", "1"],
                                  ["-k", "A"], ["--keep_chains", "A"],
                                  ["-m", "3"], ["-m", "3."], ["-m", ".34e1"], ["-D", "+2.4"],
                                  ["--min_ratio_apolar_spheres_per_pocket", "0.0"],
                                  ["--clustering_distance_measure", "e"]])
def test_other_valid_command_lines(tmp_path, args):
    result = run(tmp_path, "fpocket", "--file", "1UYD.pdb", *args)
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert n_pockets(tmp_path / "1UYD_out") >= 1


@pytest.mark.parametrize("option", ["-a", "--chain_as_ligand"])
def test_chain_as_ligand_option(tmp_path, option):
    shutil.copy(os.path.join(SAMPLE, "1g50.cif"), tmp_path)
    result = run(tmp_path, "fpocket", "-f", "1g50.cif", option, "B")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert n_pockets(tmp_path / "1g50_out", "1g50") == 1


def test_short_A_option_is_used(tmp_path):
    assert run(tmp_path, "fpocket", "-f", "1UYD.pdb").returncode == 0
    default = open(tmp_path / "1UYD_out" / "1UYD_info.txt").read()
    shutil.rmtree(tmp_path / "1UYD_out")
    assert run(tmp_path, "fpocket", "-f", "1UYD.pdb", "--number_apol_asph_pocket", "0").returncode == 0
    long_form = [l for l in open(tmp_path / "1UYD_out" / "1UYD_info.txt") if "olume" not in l]
    shutil.rmtree(tmp_path / "1UYD_out")
    assert run(tmp_path, "fpocket", "-f", "1UYD.pdb", "-A", "0").returncode == 0
    short_form = [l for l in open(tmp_path / "1UYD_out" / "1UYD_info.txt") if "olume" not in l]
    assert short_form == long_form
    assert "".join(short_form) != "".join(l for l in default.splitlines(True) if "olume" not in l)


@pytest.mark.parametrize("option", ["-F", "--fileList"])
def test_list_mode(tmp_path, option):
    os.makedirs(tmp_path / "sub")
    shutil.copy(os.path.join(SAMPLE, "1UYD.cif"), tmp_path / "sub")
    # an empty line, a Windows line ending and no final newline
    (tmp_path / "list.txt").write_bytes(b"1UYD.pdb\n\nsub/1UYD.cif\r\n3LKF.pdb")
    result = run(tmp_path, "fpocket", option, "list.txt")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    # each structure is written in its own format, as with -f
    assert os.path.isfile(tmp_path / "1UYD_out" / "1UYD_out.pdb")
    assert os.path.isfile(tmp_path / "3LKF_out" / "3LKF_out.pdb")
    assert os.path.isfile(tmp_path / "sub" / "1UYD_out" / "1UYD_out.cif")
    assert not os.path.exists(tmp_path / "sub" / "1UYD_out" / "1UYD_out.pdb")
    from_list = n_pockets(tmp_path / "1UYD_out")
    assert from_list > 1 and n_pockets(tmp_path / "3LKF_out", "3LKF") > 1
    assert n_pockets(tmp_path / "sub" / "1UYD_out") > 1
    shutil.rmtree(tmp_path / "1UYD_out")
    assert run(tmp_path, "fpocket", "-f", "1UYD.pdb").returncode == 0
    assert n_pockets(tmp_path / "1UYD_out") == from_list


def test_list_mode_errors(tmp_path):
    assert_usage_error(run(tmp_path, "fpocket", "-F", "missing.txt"), b"cannot be read")
    (tmp_path / "empty.txt").write_text("\n\n")
    assert_usage_error(run(tmp_path, "fpocket", "-F", "empty.txt"), b"is empty")


@pytest.mark.parametrize("args,message", [
    (["-Z", "99", "-q"], b"! Unknown option -Z"),
    (["-q"], b"! Unknown option -q"),
    (["--no_such_option"], b"! Unknown or ambiguous option --no_such_option"),
    (["--clustering", "2.4"], b"! Unknown or ambiguous option --clustering"),
    (["-m"], b"! Option -m requires an argument"),
    (["--max_alpha_size"], b"! Option -M requires an argument"),
    (["-m", "abc"], b"! Invalid value (abc)"),
    (["-m", "3.4abc"], b"! Invalid value (3.4abc)"),
    (["-m", ""], b"! Invalid value ()"),
    (["-m", "-1"], b"! Invalid value (-1)"),
    (["-m", "nan"], b"! Invalid value (nan)"),
    (["-M", "big"], b"! Invalid value (big)"),
    (["-m", "5", "-M", "3"], b"is larger than the maximum"),
    (["-D", "x"], b"! Invalid value (x)"),
    (["-i", "1.5"], b"! Invalid value (1.5)"),
    (["-i", "-3"], b"! Invalid value (-3)"),
    (["-i", "70000"], b"! Invalid value (70000)"),
    (["-p", "1.5"], b"! Invalid value (1.5)"),
    (["-p", "half"], b"! Invalid value (half)"),
    (["-A", "x"], b"! Invalid value (x)"),
    (["-A", "-1"], b"! Invalid value (-1)"),
    (["-v", "many"], b"! Invalid value (many)"),
    (["-l", "first"], b"! Invalid value (first)"),
    (["-u", "5"], b"! Invalid value (5)"),
    (["-C", "z"], b"! Invalid clustering method (z)"),
    (["-C", "single"], b"! Invalid clustering method (single)"),
    (["-e", "q"], b"! Invalid distance measure (q)"),
])
def test_invalid_command_line_is_an_error(tmp_path, args, message):
    result = run(tmp_path, "fpocket", "-f", "1UYD.pdb", *args)
    assert_usage_error(result, message)
    assert not os.path.exists(tmp_path / "1UYD_out")


@pytest.mark.parametrize("program", ["dpocket", "tpocket", "mdpocket"])
def test_other_programs_print_their_usage(tmp_path, program):
    result = run(tmp_path, program)
    assert result.returncode == 0
    assert ("USAGE (%s)" % program).encode() in result.stdout or b"mdpocket" in result.stdout
    assert b"Unknown option" not in result.stderr
    assert b"AddressSanitizer" not in result.stderr


def dpocket_table(path):
    with open(path) as f:
        return [line.split() for line in f]


def test_dpocket_keeps_its_own_options(tmp_path):
    """dpocket passes its command line through the fpocket parser as well: its
    own options (-o, -d, -e, -E are unknown to or different in fpocket) must
    not be errors, and fpocket options must still be taken into account.
    (The fpocket parser lets getopt reorder the arguments before dpocket reads
    them, so each dpocket option with a value is given last here.)"""
    (tmp_path / "list.txt").write_text("1UYD.pdb\tPU8\n")
    result = run(tmp_path, "dpocket", "-f", "list.txt")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Unknown option" not in result.stderr and b"Invalid" not in result.stderr
    default = dpocket_table(tmp_path / "dpout_fpocketnp.txt")
    assert len(default) > 5 and len(dpocket_table(tmp_path / "dpout_explicitp.txt")) == 2

    result = run(tmp_path, "dpocket", "-f", "list.txt", "-E", "-o", "other")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Unknown option" not in result.stderr and b"Invalid" not in result.stderr
    assert len(dpocket_table(tmp_path / "other_exp.txt")) == 2

    result = run(tmp_path, "dpocket", "-f", "list.txt", "-d", "5.0")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Unknown option" not in result.stderr and b"Invalid" not in result.stderr

    result = run(tmp_path, "dpocket", "-f", "list.txt", "-M", "4.5", "-o", "small")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert dpocket_table(tmp_path / "small_fpn.txt") != default


def test_dpocket_invalid_fpocket_value(tmp_path):
    (tmp_path / "list.txt").write_text("1UYD.pdb\tPU8\n")
    result = run(tmp_path, "dpocket", "-f", "list.txt", "-m", "abc")
    assert b"! Invalid value (abc)" in result.stderr
    assert b"AddressSanitizer" not in result.stderr
    assert result.returncode in (0, 1)
    assert not os.path.exists(tmp_path / "dpout_fpocketnp.txt")


def test_mdpocket_keeps_its_own_options(tmp_path):
    (tmp_path / "snapshots.txt").write_text("1UYD.pdb\n1UYD.pdb\n")
    result = run(tmp_path, "mdpocket", "-L", "snapshots.txt", "-o", "md")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Unknown option" not in result.stderr and b"Invalid" not in result.stderr
    assert os.path.getsize(tmp_path / "md_freq.dx") > 0


def test_tpocket_keeps_its_own_options(tmp_path):
    (tmp_path / "list.txt").write_text("1UYD.pdb\t1UYD.pdb\tPU8\n")
    result = run(tmp_path, "tpocket", "-L", "list.txt", "-d", "4.0", "-o", "p.txt", "-g", "g.txt", "-k")
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-3000:]
    assert b"Unknown option" not in result.stderr and b"Invalid" not in result.stderr
    assert b"output code 0" in result.stdout
