# -*- coding: utf-8 -*-
"""Command-line interface."""
import sys
from . import __version__
from .engine import convert_base, convert_request
from .errors import ConvertError, missing_args, unsupported, unknown_unit
from .formatter import format_result
from .parser import split_glued
from .units_data import CATEGORY_ZH, UNITS


def _encoding_ok():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        return True
    except (AttributeError, OSError, ValueError):
        return False


def _print_safe(message, chinese=True, file=None):
    output = file or sys.stdout
    if not chinese:
        message = message.encode("ascii", "replace").decode("ascii")
    print(message, file=output)


def _list(cat, chinese):
    cat = next((key for key, name in CATEGORY_ZH.items() if cat == key or (chinese and cat == name)), None)
    if cat == "base":
        _print_safe("进制：2–36", chinese)
        return 0
    if cat not in UNITS:
        raise unknown_unit(cat or "<空>", list(UNITS))
    print("符号 factor" if chinese else "Symbol factor")
    for sym, info in UNITS[cat]["units"].items():
        factor = "formula" if info["factor"] is None else str(info["factor"])
        print(f"{sym} {factor}")
    return 0


def _interactive(chinese):
    while True:
        try:
            line = input("输入 value from to（空行退出）> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            return 0
        code = run(line.split(), chinese=chinese)
        if code:
            continue


def _dialog(chinese):
    """Two short input lines per conversion for a Termux widget terminal."""
    previous = None
    while True:
        try:
            first = input("数值 源单位> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if first.lower() == "q":
            return 0
        if not first:
            if previous is None:
                print("先输入数值和源单位，例如 100 C", flush=True)
                continue
            first = previous
        parts = first.split()
        if len(parts) == 1:
            glued = split_glued(parts[0])
            parts = list(glued) if glued else parts
        if len(parts) != 2:
            print("输入格式：数值 源单位；例如 100 C", flush=True)
            continue
        previous = first
        try:
            target = input("目标单位> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if target.lower() == "q":
            return 0
        if not target:
            print("请输入目标单位，例如 F", flush=True)
            continue
        try:
            number, source, target, result, note = convert_request(*parts, target, allow_chinese=chinese)
            print(format_result(number, source, target, result), flush=True)
            if note:
                _print_safe(f"注：{note}", chinese)
        except ConvertError as exc:
            # Keep widget output short while retaining the shared error's cause and action.
            _print_safe(f"{exc.what}；{exc.why}", chinese)
            _print_safe(f"{exc.action} 示例：{exc.example}", chinese)


def run(argv=None, chinese=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if chinese is None:
        chinese = _encoding_ok()
    try:
        if "--version" in args:
            print(__version__)
            return 0
        if "--categories" in args:
            for cat, zh in CATEGORY_ZH.items():
                _print_safe(f"{cat} - {zh}" if chinese else cat, chinese)
            return 0
        if "--list" in args:
            i = args.index("--list")
            if i + 1 >= len(args):
                raise missing_args()
            return _list(args[i+1], chinese)
        if "--search" in args:
            i = args.index("--search")
            if i + 1 >= len(args):
                raise missing_args()
            key = args[i+1].casefold()
            for cat, data in UNITS.items():
                for sym, info in data["units"].items():
                    if any(key in text.casefold() for text in [sym, info["name_en"], info["name_zh"], *info["aliases"]]):
                        _print_safe(f"{cat}: {sym} - {info['name_en']} - {info['name_zh']}" if chinese else f"{cat}: {sym} - {info['name_en']}", chinese)
            return 0
        if "--interactive" in args:
            return _interactive(chinese)
        if "--dialog" in args:
            return _dialog(chinese)
        if "--paste" in args:
            try:
                line = input().strip()
            except EOFError:
                raise missing_args() from None
            if not line:
                raise missing_args()
            return run(line.split(), chinese=chinese)
        from_base = to_base = None
        for flag in ("--from-base", "--to-base"):
            if flag in args:
                i = args.index(flag)
                if i+1 >= len(args):
                    raise missing_args()
                try:
                    base = int(args[i+1])
                except ValueError:
                    raise unsupported(f"{flag} 必须是 2–36 的整数") from None
                if flag == "--from-base":
                    from_base = base
                else:
                    to_base = base
                del args[i:i+2]
        if from_base is not None or to_base is not None:
            if len(args) != 1 or to_base is None:
                raise missing_args()
            value = args[0]
            prefixes = {"0b":2,"0o":8,"0x":16}
            detected = prefixes.get(value[:2].lower(), 10)
            source_base = from_base if from_base is not None else detected
            result = convert_base(value, source_base, to_base)
            print(f"{value} (base {source_base}) = {result} (base {to_base})")
            return 0
        if len(args) == 2:
            glued = split_glued(args[0])
            if glued:
                args = [glued[0], glued[1], args[1]]
        if len(args) != 3:
            raise missing_args()
        number, source, target, result, note = convert_request(*args, allow_chinese=chinese)
        print(format_result(number, source, target, result))
        if note:
            _print_safe(f"[note: {note}]", chinese)
        return 0
    except ConvertError as exc:
        _print_safe(str(exc), chinese, sys.stderr)
        return exc.code


def main():
    raise SystemExit(run())
