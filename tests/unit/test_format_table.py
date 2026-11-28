# AC#2: format_table formats rows as word\tcount lines separated by \n and returns '' for empty input
import pytest

from wordfreq.cli import format_table


def test_format_table_multiple_rows_joined_by_newline_as_tab_separated_lines():
    rows = [("the", 42), ("cat", 7), ("sat", 3)]
    assert format_table(rows) == "the\t42\ncat\t7\nsat\t3"


def test_format_table_output_has_no_trailing_newline():
    rows = [("the", 42), ("cat", 7)]
    assert not format_table(rows).endswith("\n")


def test_format_table_single_row_formats_as_word_tab_count():
    assert format_table([("hello", 5)]) == "hello\t5"


def test_format_table_empty_input_returns_empty_string():
    assert format_table([]) == ""
