# -*- coding: utf-8 -*-
import unittest
from unit_convert.units_data import UNITS


class UnitDataTest(unittest.TestCase):
    def test_categories_and_count(self):
        self.assertEqual(len(UNITS), 12)
        self.assertGreaterEqual(sum(len(x["units"]) for x in UNITS.values()), 100)

    def test_base_factors(self):
        for cat, data in UNITS.items():
            with self.subTest(cat=cat):
                self.assertIn(data["base"], data["units"])
                if cat != "temperature":
                    self.assertEqual(data["units"][data["base"]]["factor"], 1)
