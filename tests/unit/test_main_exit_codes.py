# Criterion (AC#3): return 0 on success or 2 with non-empty stderr on invalid
# arguments or missing files; --top 0 succeeds.
#
# Subtask main-exit-codes-errors: main returns 0 for --top 0 with no rows, and
# 2 with non-empty stderr for negative --top, --min-len 0, non-integer values,
# and missing files.

import pytest

from wordfreq.cli import main


@pytest.fixture
def empty_input(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    return path


@pytest.fixture
def sample_input(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("the quick brown fox jumps over the lazy dog\n", encoding="utf-8")
    return path


def test_main_top_zero_no_rows_returns_zero(empty_input):
    assert main(["--top", "0", str(empty_input)]) == 0


def test_main_top_zero_with_rows_returns_zero(sample_input):
    assert main(["--top", "0", str(sample_input)]) == 0


def test_main_negative_top_returns_two(sample_input):
    assert main(["--top", "-1", str(sample_input)]) == 2


def test_main_negative_top_writes_stderr(sample_input, capsys):
    main(["--top", "-1", str(sample_input)])
    assert capsys.readouterr().err != ""


def test_main_min_len_zero_returns_two(sample_input):
    assert main(["--min-len", "0", str(sample_input)]) == 2


def test_main_min_len_zero_writes_stderr(sample_input, capsys):
    main(["--min-len", "0", str(sample_input)])
    assert capsys.readouterr().err != ""


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "abc"],
        ["--top", "1.5"],
        ["--min-len", "x"],
        ["--min-len", "2.5"],
    ],
    ids=["top-alpha", "top-float", "min-len-alpha", "min-len-float"],
)
def test_main_non_integer_value_returns_two(argv, sample_input):
    assert main(argv + [str(sample_input)]) == 2


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "abc"],
        ["--top", "1.5"],
        ["--min-len", "x"],
        ["--min-len", "2.5"],
    ],
    ids=["top-alpha", "top-float", "min-len-alpha", "min-len-float"],
)
def test_main_non_integer_value_writes_stderr(argv, sample_input, capsys):
    main(argv + [str(sample_input)])
    assert capsys.readouterr().err != ""


def test_main_missing_file_returns_two(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    assert main([str(missing)]) == 2


def test_main_missing_file_writes_stderr(tmp_path, capsys):
    missing = tmp_path / "does_not_exist.txt"
    main([str(missing)])
    assert capsys.readouterr().err != ""
