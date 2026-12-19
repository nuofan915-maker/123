# -*- coding: utf-8 -*-
import subprocess
import sys
import unittest
import os
from pathlib import Path


def invoke(*args):
    return subprocess.run([sys.executable, "-m", "unit_convert", *args], capture_output=True, text=True, encoding="utf-8")


class CliTest(unittest.TestCase):
    def test_success(self):
        self.assertIn("0.931323 GiB", invoke("1", "GB", "GiB").stdout)
        self.assertIn("212 F", invoke("100", "C", "F").stdout)
        self.assertIn("11111111", invoke("0xff", "--to-base", "2").stdout)

    def test_exit_codes(self):
        cases = [(("1","xyz","m"),1), (("1","km","kg"),2), (("abc","km","m"),3), (("-1","--from-base","10","--to-base","2"),4), (("1",),5)]
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertEqual(invoke(*args).returncode, expected)

    def test_gui_logic(self):
        try:
            from unit_convert.gui import calculate
        except ImportError:
            self.skipTest("Tkinter is unavailable on this platform")
        self.assertIn("212 F", calculate("100", "C", "F", "temperature")[0])
        self.assertIn("类别不匹配", calculate("5", "km", "kg", "length")[2])
        self.assertIn("11111111", calculate("0xff", "10", "2", "base")[0])
        result, note, error = calculate("5cm", "m", "km", "length")
        self.assertEqual(result, "5 m = 0.005 km")
        self.assertIn("已忽略", note)
        self.assertEqual(error, "")
        self.assertTrue(calculate("5乱码", "m", "km", "length")[2])

    def test_termux_dialog(self):
        result = subprocess.run(
            [sys.executable, "-m", "unit_convert", "--dialog"],
            input="100 C\nF\nq\n", capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("212 F", result.stdout)

    def test_termux_script(self):
        script = Path(__file__).resolve().parents[1] / "termux" / "unit-convert.sh"
        self.assertTrue(script.is_file())
        content = script.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("#!/data/data/com.termux/files/usr/bin/bash\n"))
        self.assertIn("python -m unit_convert --dialog", content)
        installed = Path.home() / ".shortcuts" / "unit-convert.sh"
        if installed.is_file() and os.name == "posix":
            self.assertTrue(os.access(installed, os.X_OK), "Termux widget script needs chmod +x")
