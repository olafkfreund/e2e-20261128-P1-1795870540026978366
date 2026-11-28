# Acceptance criterion (AC#1): count_words filters by min_len, applies top, and
# raises ValueError('min_len must be >= 1') for min_len < 1 and
# ValueError('top must be >= 0') for top < 0.

import pytest

from wordfreq.cli import count_words


SAMPLE_TEXT = "a an the cat cat sat on the mat the end"


def _as_mapping(result):
    return dict(result)


def test_count_words_min_len_excludes_short_words_keeps_long_words():
    result = _as_mapping(count_words(SAMPLE_TEXT, min_len=3))
    assert set(result) == {"the", "cat", "sat", "mat", "end"}


def test_count_words_min_len_one_keeps_all_words():
    result = _as_mapping(count_words(SAMPLE_TEXT, min_len=1))
    assert set(result) == {"a", "an", "the", "cat", "sat", "on", "mat", "end"}


def test_count_words_top_limits_result_to_two_entries():
    result = count_words(SAMPLE_TEXT, top=2)
    assert len(result) == 2


def test_count_words_top_limits_result_keeps_most_frequent_word():
    result = _as_mapping(count_words(SAMPLE_TEXT, top=2))
    assert "the" in result


def test_count_words_min_len_zero_raises_value_error_with_exact_message():
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=0)
    assert str(excinfo.value) == "min_len must be >= 1"


@pytest.mark.parametrize("min_len", [-1, -5], ids=["minus_one", "minus_five"])
def test_count_words_negative_min_len_raises_value_error_with_exact_message(min_len):
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=min_len)
    assert str(excinfo.value) == "min_len must be >= 1"


def test_count_words_negative_top_raises_value_error_with_exact_message():
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, top=-1)
    assert str(excinfo.value) == "top must be >= 0"


def test_count_words_top_zero_is_accepted_and_returns_no_entries():
    result = count_words(SAMPLE_TEXT, top=0)
    assert len(result) == 0
