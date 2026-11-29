"""Bunyi 'tititit' sederhana untuk peringatan bos (WAV, tanpa dependency)."""

import math
import struct
import wave

from . import config


def boss_beep():
    path = config.CONFIG_DIR / "boss.wav"
    config.ensure_dirs()
    rate = 8000
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        frames = bytearray()
        for _ in range(3):
            for n in range(rate // 5):
                frames.extend(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 880 * n / rate))))
            for n in range(rate // 12):
                frames.extend(struct.pack("<h", 0))
        handle.writeframes(frames)
    return path
