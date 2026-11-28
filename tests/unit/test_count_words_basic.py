# Criterion (AC#1): count_words extracts tokens, lowercases by default,
# preserves case when ignore_case=False, and sorts by (-count, word).
# Target: wordfreq/cli.py::count_words

import pytest

from wordfreq.cli import count_words


def _as_dict(result):
    """Normalise a count_words result into a {word: count} mapping."""
    return dict(result)


@pytest.mark.parametrize(
    "text,expected",
    [
        ("hello, world! foo-bar", {"hello": 1, "world": 1, "foo": 1, "bar": 1}),
        ("abc123 42 x9", {"abc123": 1, "42": 1, "x9": 1}),
        ("a_b", {"a": 1, "b": 1}),
        ("__ --- ...!!", {}),
    ],
    ids=[
        "punctuation_splits_tokens",
        "digits_kept_in_tokens",
        "underscore_is_separator",
        "only_non_alnum_yields_no_tokens",
    ],
)
def test_count_words_extracts_alnum_tokens_only(text, expected):
    result = _as_dict(count_words(text))

    assert result == expected


def test_count_words_lowercases_by_default_merges_case_variants():
    result = _as_dict(count_words("Hello HELLO hello"))

    assert result == {"hello": 3}


def test_count_words_ignore_case_false_preserves_original_case():
    result = _as_dict(count_words("Hello HELLO hello", ignore_case=False))

    assert result == {"Hello": 1, "HELLO": 1, "hello": 1}


def test_count_words_sorts_by_count_descending():
    result = list(count_words("b a b c a b"))

    assert result == [("b", 3), ("a", 2), ("c", 1)]


def test_count_words_breaks_count_ties_by_word_ascending():
    result = list(count_words("zeta alpha zeta alpha beta"))

    assert result == [("alpha", 2), ("zeta", 2), ("beta", 1)]
