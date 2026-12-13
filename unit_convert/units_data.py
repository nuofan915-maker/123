# -*- coding: utf-8 -*-
"""Unit definitions. Factors express one unit in the category base unit."""

def _category(base, rows):
    units = {}
    for symbol, factor, en, zh, aliases in rows:
        units[symbol] = {"factor": factor, "name_en": en, "name_zh": zh, "aliases": aliases.split("|") if aliases else []}
    return {"base": base, "units": units}


def _temperature(base, rows):
    data = _category(base, rows)
    formulas = {
        "C": (lambda x: x, lambda x: x),
        "F": (lambda x: (x - 32) * 5 / 9, lambda x: x * 9 / 5 + 32),
        "K": (lambda x: x - 273.15, lambda x: x + 273.15),
        "R": (lambda x: (x - 491.67) * 5 / 9, lambda x: (x + 273.15) * 9 / 5),
    }
    for symbol, (to_base, from_base) in formulas.items():
        data["units"][symbol]["to_base"] = to_base
        data["units"][symbol]["from_base"] = from_base
    return data


UNITS = {
    "length": _category("m", [
        ("mm", .001, "millimeter", "毫米", "millimetre|毫米"), ("cm", .01, "centimeter", "厘米", "centimetre|公分"),
        ("dm", .1, "decimeter", "分米", ""), ("m", 1, "meter", "米", "metre|米"),
        ("km", 1000, "kilometer", "公里", "kilometre|kms|公里|千米"), ("um", 1e-6, "micrometer", "微米", "µm|微米"),
        ("nm", 1e-9, "nanometer", "纳米", "纳米"), ("in", .0254, "inch", "英寸", "inch|inches|英寸"),
        ("ft", .3048, "foot", "英尺", "feet|英尺"), ("yd", .9144, "yard", "码", "yards|码"),
        ("mi", 1609.344, "mile", "英里", "miles|英里"), ("nmi", 1852, "nautical mile", "海里", "海里"),
        ("au", 149597870700, "astronomical unit", "天文单位", "AU|天文单位"),
        ("ly", 9.4607304725808e15, "light-year", "光年", "lightyear|光年"),
        ("pc", 3.085677581491367e16, "parsec", "秒差距", "秒差距"),
        ("cun", 1/30, "Chinese cun", "寸", "寸"), ("chi", 1/3, "Chinese chi", "尺", "尺"),
        ("zhang", 10/3, "Chinese zhang", "丈", "丈"), ("li", 500, "Chinese li", "里", "里"),
    ]),
    "weight": _category("kg", [
        ("ug", 1e-9, "microgram", "微克", "µg|微克"), ("mg", 1e-6, "milligram", "毫克", "毫克"),
        ("g", .001, "gram", "克", "grams|克"), ("kg", 1, "kilogram", "千克", "kilograms|公斤|千克"),
        ("t", 1000, "metric tonne", "吨", "tonne|吨"), ("oz", .028349523125, "ounce", "盎司", "ounces|盎司"),
        ("lb", .45359237, "pound", "磅", "lbs|pounds|磅"), ("st", 6.35029318, "stone", "英石", "英石"),
        ("ct", .0002, "carat", "克拉", "克拉"), ("jin", .5, "Chinese jin", "斤", "斤"),
        ("liang", .05, "Chinese liang", "两", "两"), ("qian", .005, "Chinese qian", "钱", "钱"),
    ]),
    "temperature": _temperature("C", [
        ("C", None, "Celsius", "摄氏度", "°C|℃|摄氏度"), ("F", None, "Fahrenheit", "华氏度", "°F|℉|华氏度"),
        ("K", None, "kelvin", "开尔文", "开尔文"), ("R", None, "Rankine", "兰氏度", "°R|兰氏度"),
    ]),
    "area": _category("m2", [
        ("mm2", 1e-6, "square millimeter", "平方毫米", "平方毫米"), ("cm2", 1e-4, "square centimeter", "平方厘米", "平方厘米"),
        ("m2", 1, "square meter", "平方米", "m²|平方米"), ("km2", 1e6, "square kilometer", "平方公里", "km²|平方千米|平方公里"),
        ("ha", 1e4, "hectare", "公顷", "公顷"), ("acre", 4046.8564224, "acre", "英亩", "英亩"),
        ("ft2", .09290304, "square foot", "平方英尺", "ft²|平方英尺"), ("in2", .00064516, "square inch", "平方英寸", "in²|平方英寸"),
        ("yd2", .83612736, "square yard", "平方码", "yd²|平方码"), ("mi2", 2589988.110336, "square mile", "平方英里", "mi²|平方英里"),
        ("mu", 2000/3, "Chinese mu", "亩", "亩"), ("are", 100, "are", "公亩", "公亩"),
    ]),
    "volume": _category("L", [
        ("mL", .001, "milliliter", "毫升", "ml|毫升"), ("L", 1, "liter", "升", "l|litre|升"),
        ("cm3", .001, "cubic centimeter", "立方厘米", "cm³|cc|立方厘米"), ("m3", 1000, "cubic meter", "立方米", "m³|立方米"),
        ("in3", .016387064, "cubic inch", "立方英寸", "in³|立方英寸"), ("ft3", 28.316846592, "cubic foot", "立方英尺", "ft³|立方英尺"),
        ("gal_us", 3.785411784, "US gallon", "美制加仑", "美制加仑"), ("gal_uk", 4.54609, "imperial gallon", "英制加仑", "英制加仑"),
        ("qt_us", .946352946, "US quart", "美制夸脱", "美制夸脱"), ("pt_us", .473176473, "US pint", "美制品脱", "美制品脱"),
        ("cup_us", .2365882365, "US cup", "美制杯", "美制杯"), ("floz_us", .0295735295625, "US fluid ounce", "美制液盎司", "美制液盎司"),
    ]),
    "time": _category("s", [
        ("ns", 1e-9, "nanosecond", "纳秒", "纳秒"), ("us", 1e-6, "microsecond", "微秒", "µs|微秒"),
        ("ms", .001, "millisecond", "毫秒", "毫秒"), ("s", 1, "second", "秒", "sec|秒"),
        ("min", 60, "minute", "分钟", "分钟"), ("h", 3600, "hour", "小时", "hr|小时"),
        ("d", 86400, "day", "天", "day|天"), ("wk", 604800, "week", "周", "week|周"),
        ("yr", 31557600, "Julian year", "儒略年", "year|年"),
    ]),
    "speed": _category("m/s", [
        ("m/s", 1, "meter per second", "米每秒", "米每秒"), ("km/h", 1/3.6, "kilometer per hour", "公里每小时", "kph|公里每小时"),
        ("mph", .44704, "mile per hour", "英里每小时", "英里每小时"), ("kn", 1852/3600, "knot", "节", "knot|节"),
        ("ft/s", .3048, "foot per second", "英尺每秒", "英尺每秒"), ("cm/s", .01, "centimeter per second", "厘米每秒", "厘米每秒"),
        ("mm/s", .001, "millimeter per second", "毫米每秒", "毫米每秒"), ("mach", 340.29, "Mach at 15 C", "马赫（15°C空气）", "马赫"),
    ]),
    "data": _category("B", [
        ("bit", .125, "bit", "比特", "b|比特|位"), ("B", 1, "byte", "字节", "byte|字节"),
        ("Kb", 125, "kilobit", "千比特", "kilobit"), ("Mb", 125000, "megabit", "兆比特", "megabit"),
        ("Gb", 125e6, "gigabit", "吉比特", "gigabit"), ("Tb", 125e9, "terabit", "太比特", "terabit"),
        ("KB", 1e3, "kilobyte", "千字节", "kilobyte"), ("MB", 1e6, "megabyte", "兆字节", "megabyte"),
        ("GB", 1e9, "gigabyte", "吉字节", "gigabyte"), ("TB", 1e12, "terabyte", "太字节", "terabyte"),
        ("KiB", 1024, "kibibyte", "二进制千字节", "kibibyte"), ("MiB", 1024**2, "mebibyte", "二进制兆字节", "mebibyte"),
        ("GiB", 1024**3, "gibibyte", "二进制吉字节", "gibibyte"), ("TiB", 1024**4, "tebibyte", "二进制太字节", "tebibyte"),
    ]),
    "pressure": _category("Pa", [
        ("Pa", 1, "pascal", "帕", "帕"), ("kPa", 1e3, "kilopascal", "千帕", "千帕"),
        ("MPa", 1e6, "megapascal", "兆帕", "兆帕"), ("bar", 1e5, "bar", "巴", "巴"),
        ("mbar", 100, "millibar", "毫巴", "毫巴"), ("atm", 101325, "standard atmosphere", "标准大气压", "标准大气压"),
        ("psi", 6894.757293168, "pound per square inch", "磅每平方英寸", "磅每平方英寸"), ("mmHg", 133.322387415, "millimeter mercury", "毫米汞柱", "毫米汞柱"),
        ("torr", 101325/760, "torr", "托", "托"),
    ]),
    "energy": _category("J", [
        ("J", 1, "joule", "焦耳", "焦耳"), ("kJ", 1e3, "kilojoule", "千焦", "千焦"),
        ("MJ", 1e6, "megajoule", "兆焦", "兆焦"), ("cal", 4.184, "thermochemical calorie", "卡", "卡"),
        ("kcal", 4184, "kilocalorie", "千卡", "千卡"), ("Wh", 3600, "watt-hour", "瓦时", "瓦时"),
        ("kWh", 3.6e6, "kilowatt-hour", "千瓦时", "度|千瓦时"), ("eV", 1.602176634e-19, "electronvolt", "电子伏", "电子伏"),
        ("BTU", 1055.05585262, "British thermal unit", "英热单位", "英热单位"),
    ]),
    "power": _category("W", [
        ("uW", 1e-6, "microwatt", "微瓦", "µW|微瓦"), ("mW", .001, "milliwatt", "毫瓦", "毫瓦"),
        ("W", 1, "watt", "瓦", "瓦"), ("kW", 1e3, "kilowatt", "千瓦", "千瓦"),
        ("MW", 1e6, "megawatt", "兆瓦", "兆瓦"), ("GW", 1e9, "gigawatt", "吉瓦", "吉瓦"),
        ("hp", 745.6998715822702, "mechanical horsepower", "机械马力", "机械马力"), ("PS", 735.49875, "metric horsepower", "公制马力", "公制马力"),
    ]),
    "angle": _category("rad", [
        ("rad", 1, "radian", "弧度", "弧度"), ("deg", 3.141592653589793/180, "degree", "度", "°|度"),
        ("grad", 3.141592653589793/200, "gradian", "百分度", "gon|百分度"), ("arcmin", 3.141592653589793/10800, "arcminute", "角分", "角分"),
        ("arcsec", 3.141592653589793/648000, "arcsecond", "角秒", "角秒"), ("turn", 2*3.141592653589793, "turn", "圈", "圈"),
        ("mrad", .001, "milliradian", "毫弧度", "毫弧度"),
    ]),
}

CATEGORY_ZH = {"length":"长度", "weight":"重量", "temperature":"温度", "area":"面积", "volume":"体积", "time":"时间", "speed":"速度", "data":"数据", "pressure":"压力", "energy":"能量", "power":"功率", "angle":"角度", "base":"进制"}

assert sum(len(c["units"]) for c in UNITS.values()) >= 100

