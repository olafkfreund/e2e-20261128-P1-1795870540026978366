# AC#3: --json output terminated with a final \n
# Verify main --json prints a JSON array of {word,count} objects ending with a newline,
# including '[]' for empty input.

import io
import json
import sys

import pytest

from wordfreq.cli import main


@pytest.fixture
def run_main_json(monkeypatch, capsys):
    """Run main(['--json']) with the given stdin text and return captured stdout."""

    def _run(stdin_text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin_text))
        main(["--json"])
        return capsys.readouterr().out

    return _run


def test_main_json_empty_input_prints_empty_array(run_main_json):
    output = run_main_json("")

    assert output == "[]\n"


def test_main_json_output_ends_with_newline(run_main_json):
    output = run_main_json("the the cat\n")

    assert output.endswith("\n")


def test_main_json_output_is_array_of_word_count_objects(run_main_json):
    output = run_main_json("the the cat\n")

    parsed = json.loads(output)
    assert isinstance(parsed, list)
    assert all(isinstance(item, dict) and set(item.keys()) == {"word", "count"} for item in parsed)


def test_main_json_output_contains_word_with_count(run_main_json):
    output = run_main_json("the the cat\n")

    parsed = json.loads(output)
    assert {"word": "the", "count": 2} in parsed
