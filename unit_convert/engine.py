# -*- coding: utf-8 -*-
"""Pure conversion functions shared by CLI and GUI."""
import math
from .errors import bad_number, unsupported
from .units_data import UNITS
from .parser import parse_number, resolve_unit
from .errors import category_mismatch


def convert(value, category, source, target):
    """Convert a finite float between canonical symbols in one category."""
    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        raise bad_number(value) from None
    if not math.isfinite(number):
        raise bad_number(value)
    if category == "base":
        return convert_base(value, int(source), int(target))
    data = UNITS[category]["units"]
    if category == "temperature":
        celsius = data[source]["to_base"](number)
        result = data[target]["from_base"](celsius)
        if celsius < -273.15 - 1e-10:
            raise unsupported("低于绝对零度的温度")
    else:
        result = number * data[source]["factor"] / data[target]["factor"]
    if not math.isfinite(result):
        raise unsupported("结果超出可表示范围")
    return result


def convert_base(value, from_base, to_base):
    """Convert a non-negative integer string between bases 2..36."""
    if not 2 <= from_base <= 36 or not 2 <= to_base <= 36:
        raise unsupported("进制必须在 2–36 之间")
    raw = str(value).strip().replace("_", "")
    if not raw or raw.startswith("-") or "." in raw:
        raise unsupported("进制仅支持非负整数")
    prefixes = {"0b":2, "0o":8, "0x":16}
    detected = prefixes.get(raw[:2].lower())
    if detected:
        if from_base != detected:
            raise unsupported(f"前缀与源进制 {from_base} 不一致")
        raw = raw[2:]
    try:
        number = int(raw, from_base)
    except ValueError:
        raise bad_number(value) from None
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if number == 0:
        return "0"
    out = ""
    while number:
        number, digit = divmod(number, to_base)
        out = digits[digit] + out
    return out


def convert_request(value, source, target, allow_chinese=True):
    """Resolve text input, convert, and return (number, source, target, result, note)."""
    source_cat, source_sym, source_note = resolve_unit(source, allow_chinese)
    target_cat, target_sym, target_note = resolve_unit(target, allow_chinese)
    if source_cat != target_cat:
        raise category_mismatch(source_sym, target_sym, source_cat, target_cat, list(UNITS[source_cat]["units"]))
    number = parse_number(value)
    result = convert(number, source_cat, source_sym, target_sym)
    notes = [x for x in (source_note, target_note) if x]
    if source_cat == "data" and ((source_sym in ("KB","MB","GB","TB") and target_sym in ("KiB","MiB","GiB","TiB")) or (target_sym in ("KB","MB","GB","TB") and source_sym in ("KiB","MiB","GiB","TiB"))):
        notes.append("十进制 1000 与二进制 1024 存储单位之间换算")
    return number, source_sym, target_sym, result, " ".join(notes)

