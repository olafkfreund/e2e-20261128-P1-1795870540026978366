"""Visible smoke tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_wordfreq_module(
    *args: str, stdin: bytes = b""
) -> subprocess.CompletedProcess[bytes]:
    """Run `python -m wordfreq` in a subprocess from the project root."""
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        cwd=PROJECT_ROOT,
        check=False,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_count_words_breaks_ties_alphabetically() -> None:
    text = "pear fig apple fig pear kiwi"
    assert count_words(text) == [("fig", 2), ("pear", 2), ("apple", 1), ("kiwi", 1)]


def test_count_words_tie_order_ignores_input_order() -> None:
    assert count_words("zeta alpha") == [("alpha", 1), ("zeta", 1)]
    assert count_words("alpha zeta") == [("alpha", 1), ("zeta", 1)]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Apple APPLE apple") == [("apple", 3)]


def test_count_words_ignore_case_false_preserves_case() -> None:
    assert count_words("Apple apple", ignore_case=False) == [("Apple", 1), ("apple", 1)]


def test_count_words_tokenizes_ascii_alphanumerics_only() -> None:
    words = [word for word, _ in count_words("don't naïve café 42")]
    assert words == ["42", "caf", "don", "na", "t", "ve"]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a an the and a", min_len=3) == [("and", 1), ("the", 1)]


def test_count_words_top_limits_rows() -> None:
    assert count_words("b a c a b", top=2) == [("a", 2), ("b", 2)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b", top=0) == []


def test_count_words_rejects_min_len_below_one() -> None:
    with pytest.raises(ValueError, match="min_len must be >= 1"):
        count_words("hello", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match="top must be >= 0"):
        count_words("hello", top=-1)


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_format_table_has_no_trailing_newline() -> None:
    assert not format_table([("apple", 3)]).endswith("\n")


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


@pytest.mark.parametrize("argv", [[], ["-"]])
def test_cli_reads_stdin_by_default_or_dash(
    argv: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stdin = io.TextIOWrapper(io.BytesIO(b"beta alpha beta\n"), encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", stdin)
    rc = main(argv)
    assert rc == 0
    assert capsys.readouterr().out == "beta\t2\nalpha\t1\n"


def test_cli_case_sensitive_flag(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Apple apple APPLE apple", encoding="utf-8")

    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "apple\t4\n"

    assert main([str(sample), "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "apple\t2\nAPPLE\t1\nApple\t1\n"


def test_cli_tsv_output_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "beta\t2\nalpha\t1\n"


def test_cli_empty_tsv_output_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "empty.txt"
    sample.write_text("  !!!\n", encoding="utf-8")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == ""


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--top", "0"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_json_output_is_array_with_single_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--json"]) == 0
    out = capsys.readouterr().out
    assert out == '[{"word": "beta", "count": 2}, {"word": "alpha", "count": 1}]\n'
    assert json.loads(out) == [
        {"word": "beta", "count": 2},
        {"word": "alpha", "count": 1},
    ]


def test_cli_json_empty_result_is_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--json", "--top", "0"]) == 0
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize(
    "extra_args",
    [["--top", "-1"], ["--min-len", "0"], ["--top", "abc"], ["--min-len", "x"]],
)
def test_cli_invalid_arguments_return_two_with_stderr(
    extra_args: list[str],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), *extra_args]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_missing_file_returns_two_with_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "missing.txt" in captured.err


def test_python_m_wordfreq_reads_stdin_by_default() -> None:
    result = run_wordfreq_module("--json", stdin=b"beta alpha beta\n")
    assert result.returncode == 0
    assert (
        result.stdout
        == b'[{"word": "beta", "count": 2}, {"word": "alpha", "count": 1}]\n'
    )


def test_python_m_wordfreq_tsv_from_file(tmp_path: Path) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Beta alpha beta", encoding="utf-8")
    result = run_wordfreq_module(str(sample), "--case-sensitive")
    assert result.returncode == 0
    assert result.stdout == b"Beta\t1\nalpha\t1\nbeta\t1\n"


def test_python_m_wordfreq_missing_file_exits_two(tmp_path: Path) -> None:
    result = run_wordfreq_module(str(tmp_path / "missing.txt"))
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr.strip() != b""
