# -*- coding: utf-8 -*-
"""Parse values and unit names without losing case-sensitive symbols."""
import difflib
import math
import re
from .errors import bad_number, unknown_unit
from .units_data import CATEGORY_ZH, UNITS

CATEGORY_PINYIN = {
    "length": "changdu", "weight": "zhongliang", "temperature": "wendu",
    "area": "mianji", "volume": "tiji", "time": "shijian",
    "speed": "sudu", "data": "shuju", "pressure": "yali",
    "energy": "nengliang", "power": "gonglv", "angle": "jiaodu",
    "base": "jinzhi",
}


def search_categories(query):
    """Rank category matches for Chinese, English and pinyin, including prefixes."""
    key = query.strip().casefold().replace(" ", "")
    if not key:
        return []
    scores = []
    for cat, zh in CATEGORY_ZH.items():
        aliases = tuple(alias.casefold() for alias in (cat, zh, CATEGORY_PINYIN[cat]))
        if key in aliases:
            score = 1.0
        elif len(key) >= 2 and any(alias.startswith(key) for alias in aliases):
            score = .9
        elif len(key) >= 5 and key.isascii():
            score = max(difflib.SequenceMatcher(None, key, alias).ratio()
                        for alias in (cat, CATEGORY_PINYIN[cat]))
        else:
            score = 0
        if score >= .72:
            scores.append((score, cat))
    scores.sort(key=lambda item: (-item[0], item[1]))
    return scores


def search_category(query):
    """Return a confident single category match, if one exists."""
    scores = search_categories(query)
    if not scores:
        return None
    return scores[0][1] if len(scores) == 1 or scores[0][0] - scores[1][0] >= .06 else None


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


def parse_gui_value(raw):
    """Read the number in a GUI input; a recognizable unit suffix is ignored."""
    text = str(raw).strip()
    try:
        return parse_number(text), ""
    except ValueError:
        pass
    parts = text.split(maxsplit=1)
    if len(parts) == 2:
        number_text, suffix = parts
    else:
        glued = split_glued(text)
        if not glued:
            raise bad_number(raw)
        number_text, suffix = glued
    number = parse_number(number_text)
    _, canonical, _ = resolve_unit(suffix.strip())
    return number, canonical


def search_units(query, limit=8):
    """Search symbols, English names and Chinese names, including close matches."""
    key = query.strip().casefold()
    if not key:
        return []
    found = []
    for cat, data in UNITS.items():
        for sym, info in data["units"].items():
            names = [sym, info["name_en"], info["name_zh"], *info["aliases"]]
            scores = []
            for name in names:
                folded = name.casefold()
                if key == folded:
                    scores.append(1.0)
                elif folded.startswith(key):
                    scores.append(.95)
                elif key in folded:
                    scores.append(.8)
                else:
                    scores.append(difflib.SequenceMatcher(None, key, folded).ratio() * .7)
            score = max(scores)
            if score >= .42:
                found.append((score, cat, sym, info["name_zh"]))
    found.sort(key=lambda item: (-item[0], item[1], item[2]))
    return [(cat, sym, zh) for _, cat, sym, zh in found[:limit]]
