# -*- coding: utf-8 -*-
import tkinter as tk
import unittest
from unit_convert.gui import App


class DesktopUiTest(unittest.TestCase):
    def test_title_sidebar_and_fuzzy_search(self):
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("GUI display is unavailable")
        try:
            root.withdraw()
            app = App(root)
            root.update_idletasks()
            self.assertEqual(root.title(), "单位换算")
            self.assertEqual(app.categories.size(), 13)
            self.assertEqual(app._key(), "length")
            for query in ("cha", "chan", "changdu", "changdi"):
                app.search_var.set(query)
                root.update()
                self.assertEqual(app._key(), "length")
                self.assertIn("类别  ·  长度", app.search_results.get(0, "end"))
            app.search_var.set("changdu")
            self.assertEqual(app._key(), "length")
            app.search_var.set("wendu")
            self.assertEqual(app._key(), "temperature")
            app.search_var.set("changdi")
            self.assertEqual(app._key(), "length")
            app.search_var.set("kilomter")
            self.assertIn(("length", "km", "公里"), app.matches)
            app.choose_match()
            self.assertTrue(app.source.get().startswith("km - "))
            app.categories.selection_clear(0, "end")
            app.categories.selection_set(2)
            app.refresh()
            self.assertTrue(any(x.startswith("C - ") for x in app.source["values"]))
        finally:
            root.destroy()
