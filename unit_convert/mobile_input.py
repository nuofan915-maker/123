"""Helpers for touch input and unit search, shared with the conversion data."""
import difflib

from .errors import bad_number
from .parser import parse_number, resolve_unit, split_glued
from .units_data import CATEGORY_ZH, UNITS


def match_category(query):
    """Recognize a complete category name without guessing from one character."""
    key = query.strip().casefold()
    for ending in ("单位换算", "换算", "单位"):
        if key.endswith(ending):
            key = key[:-len(ending)].strip()
            break
    aliases = {"质量": "weight", "容积": "volume", "容量": "volume", "进位制": "base"}
    if key in aliases:
        return aliases[key]
    for category, name in CATEGORY_ZH.items():
        if key in (category, name):
            return category
    return None


def selected_value(raw):
    """Return (numeric text, ignored unit symbol or empty string).

    The explicit original-unit selector takes precedence over a valid suffix.
    """
    value = raw.strip()
    try:
        parse_number(value)
        return value, ""
    except ValueError:
        pass
    parts = value.split()
    if len(parts) == 2:
        number, suffix = parts
    elif len(parts) == 1:
        glued = split_glued(value)
        if glued is None:
            raise bad_number(raw)
        number, suffix = glued
    else:
        raise bad_number(raw)
    parse_number(number)
    _, symbol, _ = resolve_unit(suffix)
    return number, symbol


def search_units(query, limit=6):
    """Rank symbols and localized aliases for a compact search list."""
    raw_query = query.strip()
    query = raw_query.casefold()
    if not query:
        return []
    results = []
    for category, data in UNITS.items():
        for symbol, info in data["units"].items():
            names = [symbol, info["name_zh"], info["name_en"], *info["aliases"]]
            folded = [name.casefold() for name in names]
            if raw_query == symbol:
                score = 5
            elif raw_query in info["aliases"]:
                score = 4
            elif query in folded:
                score = 3
            elif any(name.startswith(query) for name in folded):
                score = 2
            elif any(query in name for name in folded):
                score = 1
            else:
                similarity = max(difflib.SequenceMatcher(None, query, name).ratio() for name in folded)
                score = similarity if similarity >= .6 else 0
            if score:
                results.append((score, category, symbol, info["name_zh"]))
    results.sort(key=lambda item: (-item[0], item[1], item[2]))
    if results:
        best = results[0][0]
        floor = 1 if best >= 1 else max(.6, best - .15)
        results = [item for item in results if item[0] >= floor]
    return [(category, symbol, name) for _, category, symbol, name in results[:limit]]
