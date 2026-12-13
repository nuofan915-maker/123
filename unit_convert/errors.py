# -*- coding: utf-8 -*-
"""Shared CLI and GUI errors."""

class ConvertError(ValueError):
    def __init__(self, code, what, why, action, example):
        self.code = code
        self.what = what
        self.why = why
        self.action = action
        self.example = example
        super().__init__(f"{what}\n原因：{why}\n办法：{action}\n示例：{example}")


def unknown_unit(token, suggestions=()):
    hint = f"Did you mean: {', '.join(suggestions)}? " if suggestions else ""
    return ConvertError(1, f"未知单位：{token}", "输入的名称不在单位表中。", hint + "运行 --list <类别> 查看合法单位。", "unit-convert 5 km mi")


def category_mismatch(source, target, source_cat, target_cat, targets):
    return ConvertError(2, f"类别不匹配：{source} → {target}", f"{source} 属于 {source_cat}，{target} 属于 {target_cat}。", f"请选同一类别的单位；{source_cat} 可选：{', '.join(targets[:5])}。", f"unit-convert 5 {source} {targets[0] if targets else source}")


def bad_number(value):
    return ConvertError(3, f"数值格式错误：{value}", "无法解析为有限数字。", "支持 123、.5、1,000、5k；进制模式支持 0b/0o/0x。", "unit-convert 1,000 m km")


def unsupported(detail):
    return ConvertError(4, f"不支持换算：{detail}", "此输入超出当前换算规则。", "进制仅接受非负整数和 2–36 进制；对数单位暂不支持。", "unit-convert 0xff --from-base 16 --to-base 10")


def missing_args():
    return ConvertError(5, "缺少参数：Usage: unit-convert <value> <from> <to>", "普通换算需要数值、源单位和目标单位。", "补齐参数，或运行 --interactive 进入交互模式。", "unit-convert 5 km mi")

