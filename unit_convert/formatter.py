# -*- coding: utf-8 -*-
"""Consistent presentation for console and GUI."""
import math


def format_number(value):
    if value == 0:
        return "0"
    if not math.isfinite(value):
        return str(value)
    if abs(value) > 1e9 or abs(value) < 1e-6:
        return f"{value:.5e}"
    return f"{value:.6g}"


def format_result(number, source, target, result):
    return f"{format_number(number)} {source} = {format_number(result)} {target}"

