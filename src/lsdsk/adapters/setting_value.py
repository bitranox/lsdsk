"""Read the value of a ``--set`` the way the override parser and the startup line both read it.

A ``--set`` value is JSON where it is JSON and the text typed otherwise. The override parser
(:mod:`lsdsk.adapters.config.overrides`) and the line an interactive start shows
(:mod:`lsdsk.adapters.startup_notice`) must agree on that reading, and the startup line must not
import the configuration package to get it, so the reading lives here, importing pydantic-core and
nothing of lsdsk.

Contents:
    * :data:`TOO_DEEP` - what a value nested past the JSON reader's own limit reads as.
    * :func:`read_setting_value` - the value a ``--set`` text stands for.
"""

from __future__ import annotations

import math
from typing import Final, cast

import pydantic_core

__all__ = ["TOO_DEEP", "TooDeep", "read_setting_value"]

#: How a pydantic-core parse error that stopped at its own nesting limit begins. That limit is
#: about 200 levels (measured, pydantic-core 2.50), far past the 95 a ``--set`` may nest, so a
#: value stopped there is refused as too deep rather than taken as text.
_READER_TOO_DEEP: Final = "recursion limit exceeded"


class TooDeep:
    """The type of :data:`TOO_DEEP`: a value nested past what the JSON reader parses."""

    def __repr__(self) -> str:
        """The name it is known by, so a doctest or a log line can show it."""
        return "TOO_DEEP"


#: A value nested past what the JSON reader parses. Both readers refuse it as too deep.
TOO_DEEP: Final = TooDeep()


def read_setting_value(text: str) -> object:
    """The value a ``--set`` text stands for: JSON where it is JSON, the text otherwise.

    A value that would parse to NaN or infinity, or that holds a byte that is not valid UTF-8
    (a lone surrogate from argv), is the text typed. An integer is exact up to the reader's
    4300 digits; a longer one is the text typed.

    Args:
        text: The text after the ``=`` of a ``--set``.

    Returns:
        The parsed value, the text itself, or :data:`TOO_DEEP`.

    Examples:
        >>> read_setting_value("42"), read_setting_value("DEBUG"), read_setting_value("")
        (42, 'DEBUG', '')
        >>> read_setting_value("99999999999999999999999")
        99999999999999999999999
        >>> read_setting_value("1e400")
        '1e400'
        >>> read_setting_value("[" * 300 + "]" * 300)
        TOO_DEEP
    """
    if text == "":
        return text
    try:
        # Encoded first: a lone surrogate then raises UnicodeEncodeError, a ValueError, where
        # pydantic-core given the str raises TypeError.
        value = pydantic_core.from_json(text.encode("utf-8"), allow_inf_nan=False)
    except ValueError as error:
        return TOO_DEEP if str(error).startswith(_READER_TOO_DEEP) else text
    # allow_inf_nan=False refuses the NaN and Infinity literals, but a literal too large for a
    # float (1e400) still parses as infinity; keep it as the text given.
    return text if _holds_infinity(value) else value


def _holds_infinity(value: object) -> bool:
    """True when ``value`` holds an infinite float at any depth."""
    pending: list[object] = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, float) and math.isinf(item):
            return True
        if isinstance(item, dict):
            pending.extend(cast("dict[str, object]", item).values())
        elif isinstance(item, list):
            pending.extend(cast("list[object]", item))
    return False
