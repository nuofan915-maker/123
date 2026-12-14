"""Generate the short, quiet UI tap sound using only the standard library."""
import math
import struct
import wave
from pathlib import Path


def main():
    path = Path(__file__).with_name("assets") / "tap.wav"
    sample_rate = 44100
    duration = 0.12
    frames = bytearray()
    for index in range(int(sample_rate * duration)):
        time = index / sample_rate
        attack = min(1.0, time / 0.012)
        decay = math.exp(-time / 0.045)
        tone = (math.sin(2 * math.pi * 523.25 * time)
                + 0.35 * math.sin(2 * math.pi * 659.25 * time))
        sample = int(32767 * 0.16 * attack * decay * tone / 1.35)
        frames.extend(struct.pack("<h", sample))
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(frames)
    print(path)


if __name__ == "__main__":
    main()
