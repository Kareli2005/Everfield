import math
import random
import struct
import wave
from pathlib import Path

RATE = 44100
PEAK = 0.7
OUT = Path(__file__).resolve().parent.parent


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def envelope(i, count, attack, decay):
    t = i / RATE
    release = min(1.0, (count - i) / (RATE * 0.008))
    return min(1.0, t / attack) * math.exp(-t / decay) * release


def tone(start, end, seconds, decay, attack=0.004, harmonics=(1.0,)):
    count = int(RATE * seconds)
    out, phase = [], 0.0
    for i in range(count):
        phase += math.tau * (start * (end / start) ** (i / count)) / RATE
        value = sum(level * math.sin(phase * (n + 1)) for n, level in enumerate(harmonics))
        out.append(value * envelope(i, count, attack, decay))
    return out


def noise(seconds, decay, low, high, attack=0.004):
    count = int(RATE * seconds)
    low_step = 1 - math.exp(-math.tau * high / RATE)
    high_step = 1 - math.exp(-math.tau * low / RATE)
    a = b = 0.0
    out = []
    for i in range(count):
        a += low_step * (random.uniform(-1, 1) - a)
        b += high_step * (a - b)
        out.append((a - b) * envelope(i, count, attack, decay))
    return out


def mix(*layers):
    placed = [(int(RATE * at), gain, samples) for at, gain, samples in layers]
    out = [0.0] * max(at + len(samples) for at, _, samples in placed)
    for at, gain, samples in placed:
        for i, value in enumerate(samples):
            out[at + i] += value * gain
    return out


def bell(freq, seconds=0.35, decay=0.09):
    return tone(freq, freq, seconds, decay, harmonics=(1.0, 0.25, 0.1))


def click():
    return mix((0, 1.0, tone(900, 600, 0.06, 0.015, 0.002)), (0, 0.4, noise(0.02, 0.004, 1500, 6000)))


def till():
    return mix((0, 1.0, tone(150, 60, 0.18, 0.05)), (0, 1.8, noise(0.2, 0.05, 200, 1800)),
               (0.07, 0.8, noise(0.12, 0.03, 600, 3000)))


def plant():
    return mix((0, 0.8, tone(260, 130, 0.12, 0.035)), (0.02, 1.0, noise(0.12, 0.03, 400, 2200)),
               (0.09, 0.35, tone(500, 750, 0.09, 0.03)))


def water():
    layers = [(0, 0.9, noise(0.55, 0.3, 900, 4500, 0.08))]
    for i in range(14):
        freq = random.uniform(500, 1400)
        layers.append((0.03 + i * 0.033, 0.18, tone(freq, freq * 1.7, 0.05, 0.015)))
    return mix(*layers)


def harvest():
    return mix((0, 1.2, noise(0.07, 0.018, 1200, 5000)), (0.02, 0.8, tone(330, 660, 0.12, 0.05)),
               (0.1, 0.5, bell(988, 0.25, 0.06)))


def coins():
    layers = []
    for i, at in enumerate((0.0, 0.07, 0.13)):
        base = 1568 * (1 + i * 0.06)
        layers.append((at, 0.6, bell(base, 0.25, 0.05)))
        layers.append((at + 0.025, 0.5, bell(base * 1.335, 0.25, 0.07)))
    return mix(*layers)


def buy():
    return mix((0, 0.7, bell(784, 0.2, 0.06)), (0.08, 0.8, bell(1175, 0.35, 0.1)))


def level_up():
    notes = (523, 659, 784, 1047)
    layers = [(i * 0.11, 0.7, bell(freq, 0.4, 0.12)) for i, freq in enumerate(notes)]
    layers += [(0.46, 0.4, bell(freq, 0.8, 0.3)) for freq in notes[1:]]
    return mix(*layers)


def land():
    notes = (392, 523, 659)
    layers = [(i * 0.09, 0.6, bell(freq, 0.7, 0.22)) for i, freq in enumerate(notes)]
    return mix((0, 0.8, tone(110, 70, 0.3, 0.1)), *layers)


def pick_up():
    return tone(320, 640, 0.11, 0.05, harmonics=(1.0, 0.2))


def put_down():
    return mix((0, 1.0, tone(220, 110, 0.14, 0.04)), (0, 0.5, noise(0.05, 0.012, 300, 1500)))


def rotate():
    return mix((0, 0.9, noise(0.12, 0.05, 800, 3500, 0.04)), (0.07, 0.5, tone(700, 900, 0.05, 0.015)))


def error():
    note = tone(190, 170, 0.1, 0.07, harmonics=(1.0, 0.0, 0.3))
    return mix((0, 1.0, note), (0.12, 1.0, note))


SOUNDS = [click, till, plant, water, harvest, coins, buy, level_up, land,
          pick_up, put_down, rotate, error]
# Frequent or background actions sit quieter than rewards
LOUDNESS = {"click": 0.5, "water": 0.6, "rotate": 0.6, "pick_up": 0.7, "error": 0.7}


def save(name, samples):
    with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(b"".join(struct.pack("<h", int(v * 32767)) for v in samples))


def main():
    reel = []
    for sound in SOUNDS:
        name = sound.__name__
        random.seed(name)
        samples = sound()
        scale = PEAK * LOUDNESS.get(name, 1.0) / max(abs(v) for v in samples)
        samples = [v * scale for v in samples]
        save(name, samples)
        reel += samples + silence(0.7)
        print(f"{name:10} {len(samples) / RATE:.2f}s")
    save("_all", reel)


if __name__ == "__main__":
    main()
