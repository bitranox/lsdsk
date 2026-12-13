"""The reading of a ``--set`` value that the override parser and the startup line share."""

from __future__ import annotations

import pytest

from lsdsk.adapters.config.overrides import coerce_value, parse_override
from lsdsk.adapters.setting_value import TOO_DEEP, read_setting_value


@pytest.mark.os_agnostic
@pytest.mark.parametrize("raw", ["NaN", "Infinity", "-Infinity", "1e400", "[1, 1e400]", '{"a": -1e400}'])
def test_a_value_that_would_parse_to_nan_or_infinity_stays_the_text_typed(raw: str) -> None:
    assert read_setting_value(raw) == raw


@pytest.mark.os_agnostic
def test_a_lone_surrogate_from_argv_stays_the_text_typed() -> None:
    """An argv byte that is not UTF-8 reaches Python as a lone surrogate; it must not raise."""
    raw = "a" + chr(0xDCFF) + "b"
    assert read_setting_value(raw) == raw


@pytest.mark.os_agnostic
def test_a_wide_integer_inside_a_list_keeps_its_digits() -> None:
    assert read_setting_value("[99999999999999999999999]") == [99999999999999999999999]


@pytest.mark.os_agnostic
def test_a_value_nested_past_the_readers_limit_reads_as_too_deep() -> None:
    assert read_setting_value("[" * 300 + "]" * 300) is TOO_DEEP


@pytest.mark.os_agnostic
def test_a_value_nested_past_the_readers_limit_is_refused_as_too_deep() -> None:
    """Not taken as the text typed: the reader stopping short is the same refusal as one level too many."""
    with pytest.raises(ValueError, match="nests deeper than the 95 levels"):
        parse_override("lib_log_rich.x=" + "[" * 300 + "]" * 300)


@pytest.mark.os_agnostic
def test_coerce_value_hands_back_the_text_of_a_value_too_deep_to_read() -> None:
    raw = "[" * 300 + "]" * 300
    assert coerce_value(raw) == raw
