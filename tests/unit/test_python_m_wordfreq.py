# AC#3: main and python -m wordfreq read from sys.stdin by default.
# Subtask: `python -m wordfreq` reads stdin, prints ranked TSV, and exits 2
# with stderr for a missing file.

import subprocess
import sys
from pathlib import Path

import pytest


def _find_project_root() -> Path:
    for candidate in Path(__file__).resolve().parents:
        if (candidate / "pyproject.toml").is_file():
            return candidate
    msg = "could not locate project root containing pyproject.toml"
    raise RuntimeError(msg)


_PROJECT_ROOT = _find_project_root()


def _run_wordfreq(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=30,
        cwd=_PROJECT_ROOT,
    )


def test_python_m_wordfreq_reads_stdin_by_default_exits_zero():
    result = _run_wordfreq([], stdin_text="the the the cat cat dog\n")
    assert result.returncode == 0


def test_python_m_wordfreq_stdin_prints_ranked_tsv_most_frequent_first():
    result = _run_wordfreq([], stdin_text="the the the cat cat dog\n")
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    assert "the\t3" in lines
    assert lines.index("the\t3") < lines.index("cat\t2") < lines.index("dog\t1")


def test_python_m_wordfreq_stdin_output_lines_are_tab_separated():
    result = _run_wordfreq([], stdin_text="the the the cat cat dog\n")
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    assert all("\t" in line for line in lines)


def test_python_m_wordfreq_missing_file_exits_two(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = _run_wordfreq([str(missing)])
    assert result.returncode == 2


def test_python_m_wordfreq_missing_file_writes_stderr(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = _run_wordfreq([str(missing)])
    assert result.stderr.strip() != ""
