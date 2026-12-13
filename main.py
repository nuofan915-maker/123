"""Android touch interface. The conversion rules stay in unit_convert."""
from glob import glob
from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

from unit_convert.engine import convert_request
from unit_convert.errors import ConvertError
from unit_convert.formatter import format_result
from unit_convert.units_data import CATEGORY_ZH, UNITS


def _font():
    """Use a CJK system font when Android provides one."""
    for pattern in ("/system/fonts/*NotoSansCJK*", "/system/fonts/*NotoSansSC*",
                    "/system/fonts/*DroidSansFallback*"):
        matches = glob(pattern)
        if matches:
            return {"font_name": matches[0]}
    return {}


class ConverterApp(App):
    def build(self):
        self.title = "单位换算"
        Window.softinput_mode = "below_target"
        font = _font()
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))

        heading = Label(text="单位换算", font_size="24sp", size_hint_y=None, height=dp(48), **font)
        root.add_widget(heading)

        categories = [f"{CATEGORY_ZH[key]}  {key}" for key in UNITS]
        self.category_keys = list(UNITS)
        self.category = Spinner(text=categories[0], values=categories, size_hint_y=None, height=dp(52), **font)
        self.category.bind(text=self._change_category)
        root.add_widget(self.category)

        self.value = TextInput(text="1", multiline=False, hint_text="输入数值，例如 100 或 .5",
                               font_size="22sp", size_hint_y=None, height=dp(56), **font)
        root.add_widget(self.value)

        units = list(UNITS[self.category_keys[0]]["units"])
        selectors = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        self.source = Spinner(text=units[0], values=units, **font)
        self.target = Spinner(text=units[1], values=units, **font)
        selectors.add_widget(self.source)
        selectors.add_widget(self.target)
        root.add_widget(selectors)

        controls = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        swap = Button(text="交换单位", **font)
        swap.bind(on_release=self._swap)
        calculate = Button(text="换算", **font)
        calculate.bind(on_release=self._calculate)
        controls.add_widget(swap)
        controls.add_widget(calculate)
        root.add_widget(controls)

        quick = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        for label, category, source, target in (
            ("m → km", "length", "m", "km"),
            ("C → F", "temperature", "C", "F"),
            ("GB → GiB", "data", "GB", "GiB"),
        ):
            button = Button(text=label, **font)
            button.bind(on_release=lambda _button, c=category, s=source, t=target: self._quick(c, s, t))
            quick.add_widget(button)
        root.add_widget(quick)

        self.result = Label(text="选择单位并点击换算", font_size="20sp", halign="center",
                            valign="middle", text_size=(Window.width - dp(32), None), **font)
        root.add_widget(self.result)
        self.note = Label(text="", font_size="14sp", halign="center", valign="top",
                          text_size=(Window.width - dp(32), None), **font)
        root.add_widget(self.note)
        self.value.bind(on_text_validate=self._calculate)
        return root

    def _change_category(self, _spinner, selection):
        category = self.category_keys[self.category.values.index(selection)]
        units = list(UNITS[category]["units"])
        self.source.values = self.target.values = units
        self.source.text = units[0]
        self.target.text = units[1] if len(units) > 1 else units[0]
        self.result.text = "选择单位并点击换算"
        self.note.text = ""

    def _swap(self, *_args):
        self.source.text, self.target.text = self.target.text, self.source.text
        self._calculate()

    def _quick(self, category, source, target):
        self.category.text = self.category.values[self.category_keys.index(category)]
        self.source.text = source
        self.target.text = target
        self._calculate()

    def _calculate(self, *_args):
        try:
            number, source, target, result, note = convert_request(
                self.value.text, self.source.text, self.target.text
            )
            self.result.text = format_result(number, source, target, result)
            self.note.text = note
        except ConvertError as exc:
            self.result.text = exc.what
            self.note.text = f"{exc.why}\n{exc.action}"


if __name__ == "__main__":
    ConverterApp().run()

