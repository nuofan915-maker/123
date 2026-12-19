# -*- coding: utf-8 -*-
import unittest
from unit_convert.errors import ConvertError
from unit_convert.parser import parse_number, resolve_unit, split_glued, parse_gui_value, search_units, search_category, search_categories


class ParserTest(unittest.TestCase):
    def test_three_levels(self):
        self.assertEqual(resolve_unit("km")[:2], ("length", "km"))
        self.assertEqual(resolve_unit("KILOMETER")[:2], ("length", "km"))
        self.assertIn("interpreted", resolve_unit("KILOMETER")[2])
        with self.assertRaises(ConvertError) as cm:
            resolve_unit("kilom")
        self.assertIn("Did you mean", str(cm.exception))

    def test_case_and_numbers(self):
        self.assertEqual(resolve_unit("B")[:2], ("data", "B"))
        self.assertEqual(resolve_unit("b")[:2], ("data", "bit"))
        self.assertEqual(resolve_unit("m")[:2], ("length", "m"))
        with self.assertRaises(ConvertError):
            resolve_unit("M")
        self.assertEqual(parse_number("1,000"), 1000)
        self.assertEqual(parse_number("5k"), 5000)
        self.assertEqual(parse_number(".5"), .5)
        self.assertEqual(split_glued("5公里"), ("5", "公里"))
        self.assertEqual(split_glued("5km"), ("5", "km"))

    def test_gui_suffix_and_search(self):
        self.assertEqual(parse_gui_value("5cm"), (5, "cm"))
        self.assertEqual(parse_gui_value("5 m"), (5, "m"))
        self.assertEqual(parse_gui_value("5k m"), (5000, "m"))
        with self.assertRaises(ConvertError):
            parse_gui_value("5乱码")
        self.assertEqual(search_units("公里")[0][:2], ("length", "km"))
        self.assertIn(("length", "km", "公里"), search_units("kilomter"))

    def test_category_chinese_pinyin_and_typo(self):
        for query in ("长度", "cha", "chan", "changdu", "changdi", "length"):
            self.assertEqual(search_category(query), "length")
            self.assertEqual(search_categories(query)[0][1], "length")
        self.assertIsNone(search_category("zzzgarbage"))
