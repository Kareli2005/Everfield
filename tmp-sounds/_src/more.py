"""Panel, goal and animal sounds, and the two music loops."""
import math
import random
import struct
import wave
from pathlib import Path

from build import OUT, RATE, bell, mix, noise, save, tone

ASSETS = OUT.parent / "assets" / "sounds"
MUSIC_RATE = 22050
NOTES = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def voice(start, end, seconds, wobble, depth, harmonics):
    """A pitched call with vibrato, for animals"""
    count = int(RATE * seconds)
    phase, out = 0.0, []
    for i in range(count):
        t = i / count
        freq = start * (end / start) ** t * (1 + depth * math.sin(math.tau * wobble * i / RATE))
        phase += math.tau * freq / RATE
        value = sum(level * math.sin(phase * (n + 1)) for n, level in enumerate(harmonics))
        out.append(value * min(1.0, t / 0.12, (1 - t) / 0.25))
    return out


def open_panel():
    return mix((0, 0.8, tone(440, 660, 0.1, 0.05)), (0.05, 0.5, bell(880, 0.18, 0.05)))


def close_panel():
    return mix((0, 0.8, tone(620, 380, 0.11, 0.05)))


def quest():
    notes = (659, 880, 988, 1319)
    return mix(*[(i * 0.09, 0.7, bell(freq, 0.5, 0.14)) for i, freq in enumerate(notes)])


def cluck():
    note = voice(650, 420, 0.08, 30, 0.08, (1.0, 0.6, 0.4, 0.2))
    return mix((0, 1.0, note), (0.13, 0.8, note), (0.27, 1.0, voice(560, 820, 0.2, 26, 0.1, (1.0, 0.6, 0.4, 0.2))))


def moo():
    return voice(150, 112, 0.9, 5, 0.02, (1.0, 0.8, 0.6, 0.35, 0.2, 0.1))


def baa():
    return voice(420, 370, 0.6, 11, 0.07, (1.0, 0.5, 0.45, 0.25, 0.15))


def oink():
    grunt = mix((0, 1.0, voice(190, 130, 0.14, 40, 0.15, (1.0, 0.7, 0.6, 0.4))), (0, 0.6, noise(0.14, 0.06, 300, 1400)))
    return mix((0, 1.0, grunt), (0.2, 0.9, grunt))


def pitch(name):
    return 440 * 2 ** ((NOTES[name[0]] + (int(name[1]) - 4) * 12) / 12)


def pluck(freq, seconds, soft):
    count = int(MUSIC_RATE * seconds)
    out = []
    for i in range(count):
        t = i / MUSIC_RATE
        value = math.sin(math.tau * freq * t) + soft * math.sin(math.tau * freq * 2 * t) * math.exp(-t * 6)
        out.append(value * min(1.0, t / 0.012) * math.exp(-t * 2.6) * min(1.0, (seconds - t) / 0.05))
    return out


def pad(freq, seconds):
    count = int(MUSIC_RATE * seconds)
    out = []
    for i in range(count):
        t = i / MUSIC_RATE
        value = math.sin(math.tau * freq * t) + math.sin(math.tau * freq * 1.004 * t)
        out.append(value * 0.5 * min(1.0, t / 0.8, (seconds - t) / 0.8))
    return out


def song(chords, scale, beat, seed, melody_level, soft):
    """Four beats a chord; tails wrap to the start so the loop has no seam"""
    rng = random.Random(seed)
    length = int(MUSIC_RATE * beat * 4 * len(chords))
    out = [0.0] * length

    def put(at, gain, samples):
        first = int(MUSIC_RATE * at)
        for i, value in enumerate(samples):
            out[(first + i) % length] += value * gain

    step = 3
    for bar, chord in enumerate(chords):
        start = bar * beat * 4
        for name in chord:
            put(start, 0.1, pad(pitch(name), beat * 4.4))
        put(start, 0.28, pluck(pitch(chord[0]) / 2, beat * 2, 0.2))
        put(start + beat * 2, 0.2, pluck(pitch(chord[0]) / 2, beat * 2, 0.2))
        for i in range(8):
            put(start + i * beat / 2, 0.07, pluck(pitch(chord[(0, 1, 2, 1)[i % 4]]) * 2, beat, soft))
        for i in range(4):
            if rng.random() < 0.7:
                step = max(0, min(len(scale) - 1, step + rng.choice((-2, -1, -1, 1, 1, 2))))
                put(start + i * beat, melody_level, pluck(pitch(scale[step]), beat * 1.8, soft))
    peak = max(abs(v) for v in out)
    return [v * 0.5 / peak for v in out]


def save_music(name, samples):
    with wave.open(str(ASSETS / f"music_{name}.wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(MUSIC_RATE)
        file.writeframes(struct.pack(f"<{len(samples)}h", *(int(v * 32767) for v in samples)))


def main():
    for name, sound, level in (("open", open_panel, 0.4), ("close", close_panel, 0.35), ("quest", quest, 0.7),
                               ("cluck", cluck, 0.45), ("moo", moo, 0.5), ("baa", baa, 0.4), ("oink", oink, 0.5)):
        random.seed(name)
        samples = sound()
        scale = level / max(abs(v) for v in samples)
        samples = [v * scale for v in samples]
        save(name, samples)
        (ASSETS / f"{name}.wav").write_bytes((OUT / f"{name}.wav").read_bytes())

    scale = ("C5", "D5", "E5", "G5", "A5", "C6", "D6")
    day = [("C4", "E4", "G4"), ("A3", "C4", "E4"), ("F3", "A3", "C4"), ("G3", "B3", "D4"),
           ("C4", "E4", "G4"), ("E3", "G3", "B3"), ("F3", "A3", "C4"), ("G3", "B3", "D4")]
    save_music("day", song(day, scale, 0.6, 7, 0.22, 0.35))
    evening = [("A3", "C4", "E4"), ("F3", "A3", "C4"), ("C4", "E4", "G4"), ("G3", "B3", "D4"),
               ("A3", "C4", "E4"), ("D3", "F3", "A3"), ("E3", "G3", "B3"), ("A3", "C4", "E4")]
    save_music("evening", song(evening, scale[:5], 0.85, 11, 0.17, 0.15))
    print("built music and extra sounds")


if __name__ == "__main__":
    main()
