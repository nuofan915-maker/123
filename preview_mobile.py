"""Run the Android Kivy UI in a phone-sized desktop window.

Use --capture to save a sample screenshot and exit automatically.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("KIVY_HOME", str(Path(__file__).with_name(".kivy")))
os.environ["KIVY_NO_ARGS"] = "1"

from kivy.config import Config

Config.set("graphics", "width", "420")
Config.set("graphics", "height", "900")
Config.set("graphics", "resizable", "0")

from kivy.clock import Clock
from kivy.core.window import Window

from main import ConverterApp
from unit_convert.mobile_labels import unit_display


app = ConverterApp()
if any(option in sys.argv for option in ("--capture", "--capture-search", "--capture-category")):
    def example(_):
        app.change_category("temperature")
        app.source.text = unit_display("temperature", "C")
        app.target.text = unit_display("temperature", "F")
        app.value.text = "100"
        app.calculate()
        if "--capture-search" in sys.argv:
            app.search.text = "kilomter"
        if "--capture-category" in sys.argv:
            app.search.text = "长度"

    def capture(_):
        filename = ("preview_mobile_category.png" if "--capture-category" in sys.argv else
                    "preview_mobile_search.png" if "--capture-search" in sys.argv else "preview_mobile.png")
        saved = Window.screenshot(name=filename)
        if saved:
            Path(saved).replace(Path(__file__).with_name(filename))
        app.stop()

    Clock.schedule_once(example, 1)
    Clock.schedule_once(capture, 3)
app.run()
