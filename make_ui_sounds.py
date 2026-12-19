# -*- coding: utf-8 -*-
"""Generate three pairs of gentle UI sounds with only the standard library."""
import math
import struct
import wave
from pathlib import Path


ASSETS = Path(__file__).resolve().parent / "assets"


def write_sound(path, duration, notes, gain):
    rate = 44100
    samples = bytearray()
    count = int(rate * duration)
    for i in range(count):
        t = i / rate
        envelope = math.sin(math.pi * i / count) ** 2
        tone = sum(math.sin(2 * math.pi * frequency * t) * weight
                   for frequency, weight in notes)
        value = int(max(-1, min(1, tone * gain * envelope)) * 32767)
        samples.extend(struct.pack("<h", value))
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(samples)


def main():
    ASSETS.mkdir(exist_ok=True)
    styles = {
        "bell": (((520, .7), (780, .3)), ((480, .55), (720, .3), (960, .15))),
        "drop": (((690, .8), (1035, .2)), ((620, .7), (930, .3))),
        "wood": (((310, .85), (465, .15)), ((280, .8), (420, .2))),
    }
    for name, (hover, click) in styles.items():
        write_sound(ASSETS / f"{name}_hover.wav", .055, hover, .10)
        write_sound(ASSETS / f"{name}_click.wav", .105, click, .16)


if __name__ == "__main__":
    main()
