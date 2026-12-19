import unittest

from unit_convert.errors import ConvertError
from unit_convert.mobile_input import match_category, search_units, selected_value
from unit_convert.mobile_labels import short_name, unit_display
from unit_convert.units_data import UNITS


class MobileInputTest(unittest.TestCase):
    def test_category_search(self):
        self.assertEqual(match_category("长度"), "length")
        self.assertEqual(match_category("length"), "length")
        self.assertEqual(match_category("温度换算"), "temperature")
        self.assertEqual(match_category("质量"), "weight")
        self.assertIsNone(match_category("长"))

    def test_selected_unit_takes_priority(self):
        self.assertEqual(selected_value("100cm"), ("100", "cm"))
        self.assertEqual(selected_value("5km"), ("5", "km"))
        self.assertEqual(selected_value("5k"), ("5k", ""))
        self.assertEqual(selected_value("100 C"), ("100", "C"))

    def test_unknown_suffix_is_error(self):
        with self.assertRaises(ConvertError):
            selected_value("100xyz")

    def test_search(self):
        self.assertIn(("length", "km", "公里"), search_units("公里"))
        self.assertTrue(any(symbol == "km" for _, symbol, _ in search_units("kilomter")))
        self.assertFalse(any(symbol == "KB" for _, symbol, _ in search_units("kilomter")))
        self.assertEqual(search_units("GB")[0][1], "GB")
        self.assertEqual(search_units("Gb")[0][1], "Gb")
        self.assertEqual(search_units("B")[0][1], "B")
        self.assertEqual(search_units("b")[0][1], "bit")

    def test_compact_labels(self):
        self.assertEqual(unit_display("temperature", "C"), "C（摄氏）")
        self.assertEqual(unit_display("temperature", "F"), "F（华氏）")
        for category, data in UNITS.items():
            for symbol in data["units"]:
                with self.subTest(category=category, symbol=symbol):
                    self.assertLessEqual(len(short_name(category, symbol)), 3)
