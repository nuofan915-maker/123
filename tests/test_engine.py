# -*- coding: utf-8 -*-
import math
import unittest
from unit_convert.engine import convert, convert_base
from unit_convert.errors import ConvertError


PAIRS = {
    "length": [(1,"km","m",1000),(1,"mi","m",1609.344)],
    "weight": [(1,"jin","kg",.5),(1,"lb","kg",.45359237)],
    "area": [(1,"ha","m2",10000),(1,"mu","m2",2000/3)],
    "volume": [(1,"L","mL",1000),(1,"m3","L",1000)],
    "time": [(1,"h","s",3600),(1,"d","h",24)],
    "speed": [(36,"km/h","m/s",10),(1,"kn","m/s",1852/3600)],
    "data": [(1,"GB","B",1e9),(1,"GiB","B",2**30)],
    "pressure": [(1,"bar","Pa",1e5),(1,"atm","Pa",101325)],
    "energy": [(1,"kWh","J",3.6e6),(1,"cal","J",4.184)],
    "power": [(1,"kW","W",1000),(1,"PS","W",735.49875)],
    "angle": [(180,"deg","rad",math.pi),(1,"turn","deg",360)],
}


class EngineTest(unittest.TestCase):
    def test_reference_pairs(self):
        for cat, cases in PAIRS.items():
            for value, src, dst, expected in cases:
                with self.subTest(cat=cat, src=src):
                    self.assertAlmostEqual(convert(value,cat,src,dst),expected,places=8)

    def test_temperature(self):
        cases = [(0,"C","F",32),(100,"C","F",212),(-40,"C","F",-40),(0,"C","K",273.15),(32,"F","C",0)]
        for value, src, dst, expected in cases:
            self.assertAlmostEqual(convert(value,"temperature",src,dst),expected)

    def test_data_and_roundtrip(self):
        self.assertAlmostEqual(convert(1,"data","GB","GiB"),.9313225746154785)
        self.assertEqual(convert(1,"data","B","bit"),8)
        for cat, cases in PAIRS.items():
            for value, src, dst, _ in cases:
                self.assertAlmostEqual(convert(convert(value,cat,src,dst),cat,dst,src),value)

    def test_bases_and_errors(self):
        self.assertEqual(convert_base("0xff",16,2),"11111111")
        self.assertEqual(convert_base("0b101",2,16),"5")
        for value in ("-1","1.5"):
            with self.assertRaises(ConvertError) as cm:
                convert_base(value,10,16)
            self.assertEqual(cm.exception.code,4)
