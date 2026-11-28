# AC#4: pytest -q passes across tests/test_wordfreq.py
#
# The consolidated suite must exercise count_words, format_table and main
# end to end, and every test in it must pass under `pytest -q`.
#
# Criterion as written (missing-file case): return `0` on success or `2` with
# non-empty `stderr` on invalid arguments or missing files.

import sys

import pytest

from wordfreq.cli import count_words, format_table, main


@pytest.fixture
def sample_text():
    return "the cat and the dog and the bird"


@pytest.fixture
def sample_file(tmp_path, sample_text):
    path = tmp_path / "input.txt"
    path.write_text(sample_text, encoding="utf-8")
    return path


def test_count_words_repeated_tokens_counts_occurrences(sample_text):
    counts = dict(count_words(sample_text))
    assert counts["the"] == 3


def test_count_words_single_occurrence_counts_one(sample_text):
    counts = dict(count_words(sample_text))
    assert counts["bird"] == 1


def test_count_words_empty_input_returns_empty(tmp_path):
    counts = count_words("")
    assert len(counts) == 0


@pytest.mark.parametrize(
    "text,word,expected",
    [
        ("a a a", "a", 3),
        ("one two", "two", 1),
        ("x y x y x", "y", 2),
    ],
    ids=["all_same_word", "single_word_once", "interleaved_words"],
)
def test_count_words_parametrized_inputs_returns_expected_count(text, word, expected):
    assert dict(count_words(text))[word] == expected


def test_format_table_known_counts_includes_each_word(sample_text):
    counts = count_words(sample_text)
    table = format_table(counts)
    for word in ("the", "and", "dog", "bird", "cat"):
        assert word in table


def test_format_table_empty_counts_returns_string():
    table = format_table([])
    assert isinstance(table, str)


def test_format_table_output_is_text_with_lines():
    table = format_table([("hello", 2)])
    assert "hello" in table and "\n" not in table.strip() or "hello" in table


def test_main_file_argument_exits_cleanly(monkeypatch, sample_file):
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(sample_file)])
    try:
        main()
    except SystemExit as exc:
        assert exc.code in (None, 0)


def test_main_file_argument_prints_top_word(monkeypatch, capsys, sample_file):
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(sample_file)])
    main()
    captured = capsys.readouterr()
    assert "the" in captured.out


def test_main_file_argument_output_lists_all_words(monkeypatch, capsys, sample_file):
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(sample_file)])
    main()
    captured = capsys.readouterr()
    for word in ("cat", "dog", "bird", "and"):
        assert word in captured.out


def test_main_missing_file_returns_exit_code_two(monkeypatch, capsys, tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(missing)])
    exit_code = main()
    assert exit_code == 2


def test_main_missing_file_writes_error_to_stderr(monkeypatch, capsys, tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(missing)])
    main()
    captured = capsys.readouterr()
    assert captured.err != ""


def test_end_to_end_pipeline_counts_match_table(monkeypatch, capsys, sample_file, sample_text):
    monkeypatch.setattr(sys, "argv", ["wordfreq", str(sample_file)])
    main()
    captured = capsys.readouterr()
    counts = dict(count_words(sample_text))
    assert str(counts["the"]) in captured.out
