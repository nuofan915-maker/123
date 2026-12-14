"""Compact Chinese labels for the phone's unit selectors."""
from .units_data import UNITS


SHORT_NAMES = {
    "C": "摄氏", "F": "华氏", "R": "兰氏",
    "au": "天文", "mm2": "毫米²", "cm2": "厘米²", "km2": "千米²",
    "ft2": "英尺²", "in2": "英寸²", "mi2": "英里²",
    "cm3": "厘米³", "in3": "英寸³", "ft3": "英尺³",
    "gal_us": "美加仑", "gal_uk": "英加仑", "qt_us": "美夸脱",
    "pt_us": "美品脱", "floz_us": "美液盎",
    "km/h": "公里时", "mph": "英里时", "ft/s": "英尺秒",
    "cm/s": "厘米秒", "mm/s": "毫米秒", "mach": "马赫",
    "KiB": "二进千", "MiB": "二进兆", "GiB": "二进吉", "TiB": "二进太",
    "atm": "大气压", "psi": "磅压", "mmHg": "汞柱",
    "BTU": "英热", "hp": "机械马", "PS": "公制马",
}


def short_name(category, symbol):
    return SHORT_NAMES.get(symbol, UNITS[category]["units"][symbol]["name_zh"])


def unit_display(category, symbol):
    return f"{symbol}（{short_name(category, symbol)}）"
