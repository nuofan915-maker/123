# -*- coding: utf-8 -*-
"""Parse values and unit names without losing case-sensitive symbols."""
import difflib
import math
import re
from .errors import bad_number, unknown_unit
from .units_data import UNITS


EXACT = {}
FOLDED = {}
for _cat, _data in UNITS.items():
    for _symbol, _info in _data["units"].items():
        for _alias in [_symbol, _info["name_en"], _info["name_zh"], *_info["aliases"]]:
            EXACT.setdefault(_alias, (_cat, _symbol))
            FOLDED.setdefault(_alias.casefold(), set()).add((_cat, _symbol))


def resolve_unit(token, allow_chinese=True):
    """Return (category, canonical symbol, optional correction note)."""
    token = token.strip()
    if not allow_chinese and any(ord(ch) > 127 for ch in token):
        raise unknown_unit(token)
    if token in EXACT:
        cat, symbol = EXACT[token]
        return cat, symbol, ""
    # A one-character symbol's case has meaning: m is not M; b is not B.
    if len(token) == 1 and token.isalpha():
        raise unknown_unit(token)
    matches = FOLDED.get(token.casefold(), set())
    if len(matches) == 1:
        cat, symbol = next(iter(matches))
        return cat, symbol, f'[note: interpreted "{token}" as "{symbol}"]'
    if len(matches) > 1:
        raise unknown_unit(token, sorted(sym for _, sym in matches))
    choices = list(EXACT)
    close = difflib.get_close_matches(token, choices, n=3, cutoff=.6)
    if close:
        best = close[0]
        score = difflib.SequenceMatcher(None, token, best).ratio()
        if score >= .9:
            cat, symbol = EXACT[best]
            return cat, symbol, f'[note: interpreted "{token}" as "{symbol}"]'
        raise unknown_unit(token, close)
    raise unknown_unit(token)


_NUMBER = re.compile(r"^[+-]?(?:\d{1,3}(?:,\d{3})+|\d+|\d*\.\d+|\d+\.\d*)(?:[eE][+-]?\d+)?[kK]?$|^[+-]?\d+[kK]$")
_GLUED = re.compile(r"^([+-]?(?:\d{1,3}(?:,\d{3})+|\d+|\d*\.\d+)(?:[eE][+-]?\d+)?[kK]?)(\D.*)$")


def parse_number(raw):
    text = str(raw).strip()
    if not _NUMBER.fullmatch(text):
        raise bad_number(raw)
    multiplier = 1000 if text[-1:].lower() == "k" else 1
    if multiplier != 1:
        text = text[:-1]
    try:
        number = float(text.replace(",", "")) * multiplier
    except ValueError:
        raise bad_number(raw) from None
    if not math.isfinite(number):
        raise bad_number(raw)
    return number


def split_glued(raw):
    """Return (numeric text, unit text) for inputs such as 5km or 5公里."""
    match = _GLUED.fullmatch(raw.strip())
    if not match:
        return None
    number, unit = match.groups()
    if number[-1:].lower() == "k":
        joined = number[-1] + unit
        if joined in EXACT or joined.casefold() in FOLDED:
            return number[:-1], joined
    return number, unit

