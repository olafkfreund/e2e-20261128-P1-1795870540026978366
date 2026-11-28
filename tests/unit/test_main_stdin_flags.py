# AC#3: main reads stdin by default or '-', honors flags, terminates TSV with final newline, nothing for empty
import io
import sys

import pytest

from wordfreq.cli import main


@pytest.fixture
def stdin_text(monkeypatch):
    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def test_main_default_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text("the cat the dog\n")
    assert main([]) == 0


def test_main_default_reads_stdin_prints_ranked_tsv(stdin_text, capsys):
    stdin_text("the cat the dog\n")
    main([])
    assert capsys.readouterr().out == "the\t2\ncat\t1\ndog\t1\n"


def test_main_dash_path_reads_stdin_prints_ranked_tsv(stdin_text, capsys):
    stdin_text("the cat the dog\n")
    main(["-"])
    assert capsys.readouterr().out == "the\t2\ncat\t1\ndog\t1\n"


def test_main_tsv_output_ends_with_single_newline(stdin_text, capsys):
    stdin_text("alpha beta\n")
    main([])
    out = capsys.readouterr().out
    assert out.endswith("\n") and not out.endswith("\n\n")


def test_main_empty_stdin_prints_nothing(stdin_text, capsys):
    stdin_text("")
    main([])
    assert capsys.readouterr().out == ""


def test_main_empty_stdin_returns_zero(stdin_text, capsys):
    stdin_text("")
    assert main([]) == 0


def test_main_case_sensitive_flag_keeps_case_distinct(stdin_text, capsys):
    stdin_text("Hello hello\n")
    main(["--case-sensitive"])
    assert capsys.readouterr().out == "Hello\t1\nhello\t1\n"


def test_main_default_lowercases_case_variants_together(stdin_text, capsys):
    stdin_text("Hello hello\n")
    main([])
    assert capsys.readouterr().out == "hello\t2\n"


def test_main_top_flag_limits_rows(stdin_text, capsys):
    stdin_text("the cat the dog\n")
    main(["--top", "1"])
    assert capsys.readouterr().out == "the\t2\n"


def test_main_min_len_flag_filters_short_words(stdin_text, capsys):
    stdin_text("a bb ccc ccc\n")
    main(["--min-len", "2"])
    assert capsys.readouterr().out == "ccc\t2\nbb\t1\n"


def test_main_top_and_min_len_flags_combine(stdin_text, capsys):
    stdin_text("a bb ccc ccc dddd dddd dddd\n")
    main(["--min-len", "2", "--top", "2"])
    assert capsys.readouterr().out == "dddd\t3\nccc\t2\n"


def test_main_empty_output_with_top_zero_prints_nothing(stdin_text, capsys):
    stdin_text("the cat the dog\n")
    main(["--top", "0"])
    assert capsys.readouterr().out == ""
