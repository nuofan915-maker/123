# -*- coding: utf-8 -*-
"""Chinese desktop interface; all conversions use the shared engine."""
import ctypes
import sys
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
from pathlib import Path

from . import __version__
from .engine import convert_base, convert_request
from .errors import ConvertError, missing_args, unsupported
from .formatter import format_result
from .parser import parse_gui_value, search_category, search_categories, search_units
from .ui_sound import STYLES, SoundFeedback
from .units_data import CATEGORY_ZH, UNITS

BG, WHITE, INK, MUTED, BLUE = "#f3f6fb", "#ffffff", "#17243b", "#66758b", "#3867d6"
FONT = "Microsoft YaHei UI"


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius, color, tag):
    """Straight sides with four circular corners; no smoothed polygon edges."""
    r = max(0, min(radius, (x2-x1)/2, (y2-y1)/2))
    canvas.create_rectangle(x1+r, y1, x2-r, y2, fill=color, outline="", tags=tag)
    canvas.create_rectangle(x1, y1+r, x2, y2-r, fill=color, outline="", tags=tag)
    for left, top in ((x1, y1), (x2-2*r, y1), (x1, y2-2*r), (x2-2*r, y2-2*r)):
        canvas.create_oval(left, top, left+2*r, top+2*r, fill=color, outline="", tags=tag)


def calculate(value, source, target, category, custom_base=""):
    """Return (result, note, error), independently of widgets."""
    try:
        if category == "base":
            if not value.strip():
                raise missing_args()
            detected = {"0b": 2, "0o": 8, "0x": 16}.get(value[:2].lower())
            from_base = detected or (int(source) if source else 10)
            to_base = int(custom_base if target == "任意" else target)
            result = convert_base(value, from_base, to_base)
            return f"{value} ({from_base}进制) = {result} ({to_base}进制)", "", ""
        if not value.strip():
            raise missing_args()
        number, ignored = parse_gui_value(value)
        number, src, dst, result, note = convert_request(str(number), source, target)
        if ignored:
            note = f"输入中的 {ignored} 已忽略；按原单位 {src} 换算。" + (" " + note if note else "")
        return format_result(number, src, dst, result), note, ""
    except ValueError as exc:
        return "", "", str(exc if isinstance(exc, ConvertError) else unsupported("进制选择必须是 2–36 的整数"))


def _dpi():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError, ValueError):
        pass


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command):
        super().__init__(parent, width=156, height=46, bg=WHITE, highlightthickness=0, cursor="hand2")
        draw_rounded_rect(self, 1, 1, 155, 45, 14, BLUE, "button_bg")
        self.create_text(78, 23, text=text, fill=WHITE, font=(FONT, 11, "bold"))
        self.bind("<Button-1>", lambda _event: command())


class RoundedEntry(tk.Canvas):
    def __init__(self, parent, textvariable=None, size=12, height=42):
        super().__init__(parent, height=height, bg=WHITE, highlightthickness=0, bd=0)
        self.entry = tk.Entry(self, textvariable=textvariable, relief="flat", bd=0,
                              bg="#f0f4fa", fg=INK, insertbackground=INK,
                              font=(FONT, size))
        self.entry_id = self.create_window(12, height // 2, anchor="w", window=self.entry)
        self.bind("<Configure>", self._resize)
        self.bind("<Button-1>", lambda _event: self.entry.focus_set())

    def _resize(self, event):
        self.delete("field_bg")
        w, h = event.width, event.height
        draw_rounded_rect(self, 0, 0, w, h, 14, "#f0f4fa", "field_bg")
        self.tag_lower("field_bg")
        self.coords(self.entry_id, 12, h // 2)
        self.itemconfigure(self.entry_id, width=max(1, w-24))


class RoundedPanel(tk.Canvas):
    def __init__(self, parent, fill, background, padding=14, width=1, height=1):
        super().__init__(parent, width=width, height=height, bg=background,
                         highlightthickness=0, bd=0)
        self.fill_color = fill
        self.padding = padding
        self.inner = tk.Frame(self, bg=fill)
        self.window_id = self.create_window(padding, padding, anchor="nw", window=self.inner)
        self.bind("<Configure>", self._resize)

    def _resize(self, event):
        self.delete("panel_bg")
        w, h, r = event.width, event.height, 17
        draw_rounded_rect(self, 0, 0, w, h, r, self.fill_color, "panel_bg")
        self.tag_lower("panel_bg")
        self.itemconfigure(self.window_id, width=max(1,w-2*self.padding),
                           height=max(1,h-2*self.padding))


class App:
    def __init__(self, root):
        self.root = root
        root.title("单位换算")
        root.geometry("940x620")
        root.minsize(760, 520)
        root.configure(bg=BG)
        root.option_add("*Font", (FONT, 11))
        families = set(tkfont.families(root))
        self.title_font = next((name for name in ("STXingkai", "KaiTi", "Microsoft YaHei UI")
                                if name in families), FONT)
        self.side_font = next((name for name in ("KaiTi", "Microsoft YaHei UI")
                               if name in families), FONT)
        self.sound = SoundFeedback()
        self._hover_rows = {}
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Soft.TCombobox", padding=8, fieldbackground=WHITE, background=WHITE,
                        bordercolor="#dbe4f1", lightcolor="#dbe4f1", darkcolor="#dbe4f1")
        style.map("Soft.TCombobox", fieldbackground=[("readonly", WHITE)])

        shell = tk.Frame(root, bg=BG, padx=22, pady=18)
        shell.pack(fill="both", expand=True)
        tk.Label(shell, text="单位换算", font=(self.title_font, 25, "bold"), fg=INK, bg=BG).pack(anchor="w")
        tk.Label(shell, text="输入数值，选择单位，轻松得到结果", font=(FONT, 10), fg=MUTED, bg=BG).pack(anchor="w")
        content = tk.Frame(shell, bg=BG)
        content.pack(fill="both", expand=True, pady=(17,0))

        sidebar_panel = RoundedPanel(content, "#e9eff9", BG, padding=13, width=174)
        sidebar_panel.pack(side="left", fill="y", padx=(0,15))
        sidebar = sidebar_panel.inner
        tk.Label(sidebar, text="换算类别", bg="#e9eff9", fg=MUTED,
                 font=(self.side_font, 12, "bold")).pack(anchor="w", pady=(0,8))
        self.categories = tk.Listbox(sidebar, selectmode="browse", exportselection=False,
                                     activestyle="none", relief="flat", bd=0, highlightthickness=0,
                                     bg="#e9eff9", fg=INK, selectbackground="#d4e2ff",
                                     selectforeground=BLUE, font=(self.side_font, 12))
        self.categories.pack(fill="both", expand=True)
        for name in CATEGORY_ZH.values():
            self.categories.insert("end", "  " + name)
        self.categories.bind("<<ListboxSelect>>", self.refresh)
        self.categories.bind("<Motion>", self._hover_list_row)

        main_panel = RoundedPanel(content, WHITE, BG, padding=17)
        main_panel.pack(side="left", fill="both", expand=True)
        main = main_panel.inner
        main.grid_columnconfigure(0, weight=2)
        main.grid_columnconfigure(1, weight=1)
        main.grid_columnconfigure(2, weight=1)
        main.grid_rowconfigure(8, weight=1)

        tk.Label(main, text="搜索类别或单位", bg=WHITE, fg=INK,
                 font=(FONT, 11, "bold")).grid(row=0, column=0, columnspan=3, sticky="w")
        self.search_var = tk.StringVar()
        search_field = RoundedEntry(main, textvariable=self.search_var)
        self.search = search_field.entry
        search_field.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(7,2))
        self.search_var.trace_add("write", self._search_changed)
        self.matches = []
        self.search_results = tk.Listbox(main, height=4, relief="flat", bd=4, bg="#f0f4fa",
                                         fg=INK, selectbackground="#d4e2ff", selectforeground=BLUE,
                                         font=(FONT, 10))
        self.search_results.grid(row=2, column=0, columnspan=3, sticky="ew")
        self.search_results.grid_remove()
        self.search_results.bind("<Double-Button-1>", self.choose_match)
        self.search_results.bind("<Return>", self.choose_match)
        self.search_results.bind("<Motion>", self._hover_list_row)
        tk.Label(main, text="类别支持中文或拼音实时定位；单位可搜索名称或符号", bg=WHITE,
                 fg=MUTED, font=(FONT, 9)).grid(row=3, column=0, columnspan=3, sticky="w", pady=(0,18))

        for col, text in enumerate(("数值", "原单位", "目标单位")):
            tk.Label(main, text=text, bg=WHITE, fg=INK, font=(FONT, 11, "bold")).grid(row=4, column=col, sticky="w", pady=(0,7))
        value_field = RoundedEntry(main, size=13)
        self.value = value_field.entry
        value_field.grid(row=5, column=0, sticky="ew", padx=(0,10))
        self.source = ttk.Combobox(main, state="readonly", style="Soft.TCombobox", width=14)
        self.source.grid(row=5, column=1, sticky="ew", padx=(0,10))
        self.target = ttk.Combobox(main, state="readonly", style="Soft.TCombobox", width=14)
        self.target.grid(row=5, column=2, sticky="ew")
        self.target.bind("<<ComboboxSelected>>", self._show_custom)
        self.custom = tk.Entry(main, relief="flat", bd=6, bg="#f0f4fa", fg=INK, font=(FONT, 10))
        self.custom.insert(0, "36")
        self.custom.grid(row=6, column=2, sticky="ew", pady=(5,0))
        self.custom.grid_remove()
        RoundedButton(main, "开始换算", self.calculate).grid(row=7, column=0, columnspan=3, pady=(20,15))

        result_panel = RoundedPanel(main, "#eef3ff", WHITE, padding=14, height=104)
        result_panel.grid(row=8, column=0, columnspan=3, sticky="nsew")
        result_card = result_panel.inner
        tk.Label(result_card, text="换算结果", fg=MUTED, bg="#eef3ff", font=(FONT, 10)).pack(anchor="w")
        self.result = tk.StringVar(value="等待输入…")
        tk.Label(result_card, textvariable=self.result, fg=INK, bg="#eef3ff", font=(FONT, 19, "bold"),
                 wraplength=560, justify="left").pack(anchor="w", pady=(5,0))
        self.hint = tk.StringVar()
        self.hint_label = tk.Label(main, textvariable=self.hint, fg=MUTED, bg=WHITE,
                                   font=(FONT, 9), wraplength=600, justify="left", anchor="nw")
        self.hint_label.grid(row=9, column=0, columnspan=3, sticky="ew", pady=(8,0))
        footer = tk.Frame(main, bg=WHITE)
        footer.grid(row=10, column=0, columnspan=3, sticky="e", pady=(8,0))
        ttk.Button(footer, text="单位表", command=self.show_units).pack(side="left", padx=5)
        ttk.Button(footer, text="关于", command=self.about).pack(side="left")
        self.sound_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(footer, text="音效", variable=self.sound_var,
                        command=self._toggle_sound).pack(side="left", padx=(10,0))
        self.sound_style = ttk.Combobox(footer, state="readonly", values=list(STYLES), width=6)
        self.sound_style.set("柔铃")
        self.sound_style.pack(side="left", padx=(5,0))
        self.sound_style.bind("<<ComboboxSelected>>", lambda _event: self.sound.set_style(self.sound_style.get()))
        root.bind("<Return>", self._enter)
        root.bind_all("<Enter>", self._hover_sound, add="+")
        root.bind_all("<Button-1>", self._click_sound, add="+")
        self.categories.selection_set(0)
        self.refresh()
        self.value.focus_set()

    def _key(self):
        selected = self.categories.curselection()
        return list(CATEGORY_ZH)[selected[0] if selected else 0]

    def refresh(self, _event=None):
        key = self._key()
        if key == "base":
            options = ["2", "8", "10", "16", "36"]
            self.source["values"] = options
            self.target["values"] = options + ["任意"]
            self.source.set("10")
            self.target.set("16")
        else:
            options = [f"{sym} - {info['name_zh']}" for sym, info in UNITS[key]["units"].items()]
            self.source["values"] = options
            self.target["values"] = options
            self.source.current(0)
            self.target.current(min(1, len(options)-1))
        self._show_custom()
        self.result.set("等待输入…")
        self.hint.set("")

    def _search_changed(self, *_args):
        if not hasattr(self, "search_results"):
            return
        query = self.search_var.get()
        category_scores = search_categories(query)
        category = search_category(query)
        if category:
            index = list(CATEGORY_ZH).index(category)
            if self._key() != category:
                self.categories.selection_clear(0, "end")
                self.categories.selection_set(index)
                self.categories.see(index)
                self.refresh()
            self.hint.set(f"已自动定位到{CATEGORY_ZH[category]}；可直接输入数值。")
        self.matches = ([(cat, None, CATEGORY_ZH[cat]) for _, cat in category_scores[:5]]
                        if category_scores else search_units(query))
        self.search_results.delete(0, "end")
        for cat, sym, zh in self.matches:
            label = f"类别  ·  {zh}" if sym is None else f"{CATEGORY_ZH[cat]}  ·  {sym} - {zh}"
            self.search_results.insert("end", label)
        if self.matches:
            self.search_results.grid()
            self.search_results.selection_set(0)
        else:
            self.search_results.grid_remove()

    def _toggle_sound(self):
        self.sound.enabled = self.sound_var.get()

    def _interactive_widget(self, widget):
        return isinstance(widget, (RoundedButton, RoundedEntry)) or widget.winfo_class() in (
            "Entry", "Listbox", "TCombobox", "TButton", "TCheckbutton")

    def _hover_sound(self, event):
        if self._interactive_widget(event.widget):
            self.sound.play("hover")

    def _click_sound(self, event):
        if self._interactive_widget(event.widget):
            self.sound.play("click")

    def _hover_list_row(self, event):
        widget = event.widget
        if widget.size() == 0:
            return
        row = widget.nearest(event.y)
        if self._hover_rows.get(widget) != row:
            self._hover_rows[widget] = row
            self.sound.play("hover")

    def choose_match(self, _event=None):
        if not self.matches:
            return
        selected = self.search_results.curselection()
        cat, sym, _ = self.matches[selected[0] if selected else 0]
        index = list(CATEGORY_ZH).index(cat)
        self.categories.selection_clear(0, "end")
        self.categories.selection_set(index)
        self.categories.see(index)
        self.refresh()
        if sym is not None:
            self.source.set(next(option for option in self.source["values"] if option.startswith(sym + " - ")))
        self.search_results.grid_remove()
        self.hint.set(f"已定位到 {sym or CATEGORY_ZH[cat]}；输入数值后选择目标单位。")
        self.value.focus_set()

    def _enter(self, event):
        if event.widget in (self.search, self.search_results):
            self.choose_match()
        else:
            self.calculate()

    def _show_custom(self, _event=None):
        if self._key() == "base" and self.target.get() == "任意":
            self.custom.grid()
        else:
            self.custom.grid_remove()

    def calculate(self):
        key = self._key()
        src = self.source.get() if key == "base" else self.source.get().split(" - ", 1)[0]
        dst = self.target.get() if key == "base" else self.target.get().split(" - ", 1)[0]
        result, note, error = calculate(self.value.get(), src, dst, key, self.custom.get())
        self.result.set(result or "等待输入…")
        self.hint.set(error or note)
        self.hint_label.configure(fg="#c43e4c" if error else MUTED)

    def show_units(self):
        win = tk.Toplevel(self.root)
        win.title("单位表 · " + CATEGORY_ZH[self._key()])
        win.geometry("430x480")
        box = tk.Listbox(win, font=(FONT, 11), relief="flat", bd=12)
        box.pack(fill="both", expand=True)
        key = self._key()
        if key == "base":
            for base in range(2, 37):
                box.insert("end", f"{base} 进制")
        else:
            for sym, info in UNITS[key]["units"].items():
                box.insert("end", f"{sym} - {info['name_zh']} - {info['name_en']}")

    def about(self):
        win = tk.Toplevel(self.root)
        win.title("关于 · 单位换算")
        ttk.Label(win, text=f"单位换算 {__version__}\n本地开源单位换算工具", padding=24,
                  font=(FONT, 11)).pack()


def main():
    _dpi()
    root = tk.Tk()
    icon_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    try:
        root.iconbitmap(default=str(icon_root / "assets" / "unit-convert.ico"))
    except (OSError, tk.TclError):
        pass
    App(root)
    root.mainloop()
