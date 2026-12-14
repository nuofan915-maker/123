"""Android touch UI; the same Python module can run as a desktop preview."""
import os
from glob import glob
from pathlib import Path

from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput

from unit_convert.engine import convert_base, convert_request
from unit_convert.errors import ConvertError
from unit_convert.formatter import format_result
from unit_convert.mobile_input import match_category, search_units, selected_value
from unit_convert.mobile_labels import unit_display
from unit_convert.units_data import CATEGORY_ZH, UNITS

BG = (.96, .97, .96, 1)
WHITE = (1, 1, 1, 1)
INK = (.14, .22, .23, 1)
MUTED = (.4, .48, .48, 1)
GREEN = (.14, .52, .47, 1)
PALE = (.87, .95, .92, 1)
ASSETS = Path(__file__).with_name("assets")
HAND_FONT = ASSETS / "fonts" / "MaShanZheng-Regular.ttf"
BODY_FONT = ASSETS / "fonts" / "LXGWWenKai-Regular.ttf"
TAP_SOUND = ASSETS / "tap.wav"
_tap_sound = None
_tap_sound_loaded = False
DEFAULT_PAIRS = {
    "length": ("m", "km"), "weight": ("kg", "g"),
    "temperature": ("C", "F"), "area": ("m2", "km2"),
    "volume": ("L", "mL"), "time": ("h", "min"),
    "speed": ("km/h", "m/s"), "data": ("GB", "GiB"),
    "pressure": ("kPa", "psi"), "energy": ("kWh", "J"),
    "power": ("W", "kW"), "angle": ("deg", "rad"),
}


def play_tap():
    global _tap_sound, _tap_sound_loaded
    if not _tap_sound_loaded:
        _tap_sound_loaded = True
        if TAP_SOUND.is_file():
            _tap_sound = SoundLoader.load(str(TAP_SOUND))
            if _tap_sound is not None:
                _tap_sound.volume = 0.7
    if _tap_sound is not None:
        _tap_sound.stop()
        _tap_sound.play()


def font():
    if BODY_FONT.is_file():
        return {"font_name": str(BODY_FONT)}
    patterns = ["/system/fonts/*NotoSansCJK*", "/system/fonts/*NotoSansSC*",
                "/system/fonts/*DroidSansFallback*"]
    if os.name == "nt":
        patterns += [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]
    for pattern in patterns:
        matches = glob(pattern)
        if matches:
            return {"font_name": matches[0]}
    return {}


FONT = font()


def rounded(widget, fill=WHITE, radius=16):
    with widget.canvas.before:
        Color(*fill)
        shape = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
    widget.bind(pos=lambda w, _: setattr(shape, "pos", w.pos),
                size=lambda w, _: setattr(shape, "size", w.size))
    return widget


class SoftButton(Button):
    def __init__(self, fill=PALE, foreground=INK, **kwargs):
        super().__init__(background_normal="", background_down="", background_color=(0, 0, 0, 0),
                         color=foreground, **FONT, **kwargs)
        rounded(self, fill, 14)
        self.bind(on_press=lambda *_: play_tap())


class SoundSpinner(Spinner):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        rounded(self, PALE, 14)
        self.bind(on_press=lambda *_: play_tap())


class UnitOption(SpinnerOption):
    def __init__(self, **kwargs):
        super().__init__(**FONT, **kwargs)


def label(text, size=16, color=INK, height=None):
    kwargs = dict(text=text, font_size=f"{size}sp", color=color, **FONT)
    if height is not None:
        kwargs.update(size_hint_y=None, height=dp(height))
    return Label(**kwargs)


class ConverterApp(App):
    def build(self):
        self.title = "单位换算"
        Window.clearcolor = BG
        Window.softinput_mode = "below_target"
        self.category_key = "length"
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        heading = label("单位换算", 26, height=48)
        if HAND_FONT.is_file():
            heading.font_name = str(HAND_FONT)
        root.add_widget(heading)
        body = BoxLayout(spacing=dp(10))
        root.add_widget(body)

        rail = ScrollView(size_hint_x=None, width=dp(82), do_scroll_x=False)
        rail_list = BoxLayout(orientation="vertical", spacing=dp(6), size_hint_y=None)
        rail_list.bind(minimum_height=rail_list.setter("height"))
        self.category_buttons = {}
        for key, name in CATEGORY_ZH.items():
            button = SoftButton(text=name, size_hint_y=None, height=dp(48),
                                fill=GREEN if key == "length" else WHITE,
                                foreground=WHITE if key == "length" else INK)
            if HAND_FONT.is_file():
                button.font_name = str(HAND_FONT)
                button.font_size = "19sp"
            button.bind(on_release=lambda _, category=key: self.change_category(category))
            rail_list.add_widget(button)
            self.category_buttons[key] = button
        rail.add_widget(rail_list)
        body.add_widget(rail)

        content = BoxLayout(orientation="vertical", spacing=dp(10))
        body.add_widget(content)
        search_box = BoxLayout(size_hint_y=None, height=dp(52))
        rounded(search_box)
        self.search = TextInput(multiline=False, hint_text="搜索单位，如 公里、km",
                                font_size="16sp", foreground_color=INK,
                                background_normal="", background_active="", background_color=(0, 0, 0, 0),
                                padding=(dp(12), dp(12)), **FONT)
        self.search.bind(text=self.search_changed)
        self.search.bind(focus=lambda _, focused: play_tap() if focused else None)
        search_box.add_widget(self.search)
        content.add_widget(search_box)
        self.search_results = BoxLayout(orientation="vertical", spacing=dp(4), size_hint_y=None, height=0)
        content.add_widget(self.search_results)

        form = BoxLayout(orientation="vertical", spacing=dp(7), padding=dp(12),
                         size_hint_y=None, height=dp(264))
        rounded(form)
        form.add_widget(label("输入数值", 15, MUTED, 28))
        value_box = BoxLayout(size_hint_y=None, height=dp(48))
        rounded(value_box, BG, 12)
        self.value = TextInput(text="1", multiline=False, hint_text="例如 100 或 1,000",
                               font_size="20sp", foreground_color=INK, background_normal="",
                               background_active="", background_color=(0, 0, 0, 0),
                               padding=(dp(12), dp(10)), **FONT)
        self.value.bind(on_text_validate=self.calculate)
        self.value.bind(focus=lambda _, focused: play_tap() if focused else None)
        value_box.add_widget(self.value)
        form.add_widget(value_box)
        form.add_widget(label("按所选原单位换算；已识别的后缀会忽略", 12, MUTED, 22))
        titles = BoxLayout(size_hint_y=None, height=dp(28))
        titles.add_widget(label("原单位", 15, MUTED))
        titles.add_widget(label("目标单位", 15, MUTED))
        form.add_widget(titles)
        selectors = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        units = [unit_display("length", symbol) for symbol in UNITS["length"]["units"]]
        self.source = SoundSpinner(text=unit_display("length", "m"), values=units, option_cls=UnitOption,
                              background_normal="", background_color=(0, 0, 0, 0), color=INK, font_size="14sp", **FONT)
        self.target = SoundSpinner(text=unit_display("length", "km"), values=units, option_cls=UnitOption,
                              background_normal="", background_color=(0, 0, 0, 0), color=INK, font_size="14sp", **FONT)
        selectors.add_widget(self.source)
        selectors.add_widget(self.target)
        form.add_widget(selectors)
        self.unit_help = label("", 12, MUTED, 26)
        form.add_widget(self.unit_help)
        self.source.bind(text=self.update_unit_help)
        self.target.bind(text=self.update_unit_help)
        self.update_unit_help()
        content.add_widget(form)

        actions = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        swap = SoftButton(text="交换")
        swap.bind(on_release=self.swap)
        convert = SoftButton(text="换算", fill=GREEN, foreground=WHITE)
        convert.bind(on_release=self.calculate)
        actions.add_widget(swap)
        actions.add_widget(convert)
        content.add_widget(actions)
        result_card = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(4),
                                size_hint_y=None, height=dp(136))
        rounded(result_card)
        result_card.add_widget(label("换算结果", 15, MUTED, 28))
        self.result = label("输入数值后点击换算", 19)
        self.result.halign = "center"
        self.result.bind(size=lambda w, _: setattr(w, "text_size", (w.width, None)))
        result_card.add_widget(self.result)
        self.note = label("", 13, MUTED, 38)
        self.note.bind(size=lambda w, _: setattr(w, "text_size", (w.width, None)))
        result_card.add_widget(self.note)
        content.add_widget(result_card)
        self.value.bind(text=self.invalidate_result)
        self.source.bind(text=self.invalidate_result)
        self.target.bind(text=self.invalidate_result)
        content.add_widget(Label())
        return root

    def invalidate_result(self, *_):
        self.result.text = "输入数值后点击换算"
        self.note.text = ""

    def change_category(self, category):
        previous = self.category_key
        self.category_key = category
        for key in (previous, category):
            button = self.category_buttons[key]
            button.color = WHITE if key == category else INK
            button.canvas.before.clear()
            rounded(button, GREEN if key == category else WHITE, 14)
        units = ([f"{base}（进制）" for base in range(2, 37)] if category == "base" else
                 [unit_display(category, symbol) for symbol in UNITS[category]["units"]])
        self.source.values = self.target.values = units
        if category == "base":
            self.source.text, self.target.text = "10（进制）", "2（进制）"
        else:
            source, target = DEFAULT_PAIRS[category]
            self.source.text = unit_display(category, source)
            self.target.text = unit_display(category, target)
        self.result.text = "输入数值后点击换算"
        self.note.text = ""
        self.update_unit_help()

    def update_unit_help(self, *_):
        if self.category_key == "base":
            self.unit_help.text = "仅支持整数；进制范围 2–36"
            return
        units = UNITS[self.category_key]["units"]
        source = self.source.text.split("（", 1)[0]
        target = self.target.text.split("（", 1)[0]
        if source in units and target in units:
            self.unit_help.text = f"{units[source]['name_zh']} → {units[target]['name_zh']}"

    def search_changed(self, _, query):
        self.search_results.clear_widgets()
        category = match_category(query)
        if category is not None:
            if category != self.category_key:
                self.change_category(category)
            self.search_results.height = dp(38)
            self.search_results.add_widget(label(f"已切换到{CATEGORY_ZH[category]} · 请选择单位", 12))
            return
        matches = search_units(query, limit=4)
        self.search_results.height = dp(42 * len(matches))
        for category, symbol, name in matches:
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(4))
            rounded(row)
            title = label(f"{CATEGORY_ZH[category]} · {name} {symbol}", 12)
            row.add_widget(title)
            for role, caption in (("source", "原"), ("target", "目标")):
                button = SoftButton(text=caption, size_hint_x=None, width=dp(42), font_size="12sp")
                button.bind(on_release=lambda _, c=category, s=symbol, r=role: self.choose_result(c, s, r))
                row.add_widget(button)
            self.search_results.add_widget(row)

    def choose_result(self, category, symbol, role="source"):
        changed_category = category != self.category_key
        if category != self.category_key:
            self.change_category(category)
        selected = self.source if role == "source" else self.target
        selected.text = unit_display(category, symbol)
        self.search.text = ""
        if changed_category:
            self.note.text = f"已切换到{CATEGORY_ZH[category]}；请确认另一单位"
        self.value.focus = True

    def swap(self, *_):
        self.source.text, self.target.text = self.target.text, self.source.text
        self.calculate()

    def calculate(self, *_):
        try:
            source_symbol = self.source.text.split("（", 1)[0]
            target_symbol = self.target.text.split("（", 1)[0]
            if self.category_key == "base":
                result = convert_base(self.value.text, int(source_symbol), int(target_symbol))
                self.result.text = f"{self.value.text} → {result}"
                self.note.text = f"{source_symbol} 进制 → {target_symbol} 进制"
            else:
                value, ignored = selected_value(self.value.text)
                number, source, target, result, note = convert_request(value, source_symbol, target_symbol)
                self.result.text = format_result(number, source, target, result)
                ignored_note = f"输入中的 {ignored} 已忽略；按原单位 {source} 换算" if ignored else ""
                self.note.text = "；".join(part for part in (ignored_note, note) if part)
        except ConvertError as exc:
            self.result.text = exc.what
            self.note.text = {
                1: "请检查输入后缀，或搜索单位",
                3: "请用 123、.5、1,000 或 5k",
                4: "进制仅支持 2–36 的非负整数",
            }.get(exc.code, exc.action)


if __name__ == "__main__":
    ConverterApp().run()
