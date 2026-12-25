"""Mixes the sound effects in assets/audio from downloaded CC0 sounds (assets/audio/CREDITS.md).

python tools/sfx/build.py <folder with the unpacked sources> [ninja mo common ...]

Needs numpy, scipy and soundfile (use a virtual environment outside the project).
Recipes are in recipes.py. A recipe is one or more layers separated by "|":

    source [@delay] [g gain in dB] [p pitch] [l length] [s skip] [lp Hz] [hp Hz] [fi fade-in] [raw] [rev]

    "sword.4 p0.9 | impact_punch_heavy_000 g-3 @0.05 l0.4"

Sources are named by their file name or the start of it, with a folder in front where that is
ambiguous ("25-CC0/shot_01"). Every layer starts where its sound becomes audible unless it says "raw",
and all layers are equally loud before their gain.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from math import gcd

import numpy as np
import soundfile as sf
from scipy import signal

from recipes import COMMON, LEVELS, MOVES, SCENES

RATE = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "audio")
PEAK = 10 ** (-1.0 / 20)
LONGEST = 3.2
_files = []


def index(root):
    for folder, _, names in os.walk(root):
        for name in names:
            if name.lower().endswith((".wav", ".ogg", ".flac", ".mp3")) and not name.startswith("._"):
                _files.append(os.path.join(folder, name).replace("\\", "/"))
    _files.sort()


def find(name):
    folder, _, start = name.rpartition("/")
    near = [f for f in _files if folder in f]
    exact = [f for f in near if os.path.basename(f).rsplit(".", 1)[0] == start]
    found = exact or [f for f in near if os.path.basename(f).startswith(start)]
    # The same sound may be there as .flac and .ogg.
    if len({os.path.splitext(f)[0] for f in found}) != 1:
        raise ValueError(f"{name!r} matches {len(found)} sources")
    return found[0]


def loudness(x):
    """Loudest 100 ms in dB, weighted like ITU-R BS.1770 (less bass, more presence)."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1, -2, 1], [1, -1.99004745483398, 0.99007225036621]
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, np.pad(x, (0, RATE // 10)))) ** 2
    total = np.concatenate([[0.0], np.cumsum(y)])
    n = RATE // 10
    return 10 * np.log10((total[n:] - total[:-n]).max() / n + 1e-12)


def onset(x):
    """First sample within 26 dB of the loudest 5 ms."""
    n = RATE // 200
    blocks = np.sqrt((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    return int(np.argmax(blocks > blocks.max() * 0.05)) * n


def fade(x, start, end):
    a, b = min(int(start * RATE), len(x)), min(int(end * RATE), len(x))
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a, endpoint=False)
    if b:
        x[len(x) - b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def layer(text):
    words = text.split()
    opts = {"@": 0.0, "g": 0.0, "p": 1.0, "l": 3.0, "s": 0.0, "lp": 0.0, "hp": 0.0, "fi": 0.0}
    names, flags = [], set()
    for word in words:
        key = next((k for k in ("lp", "hp", "fi", "@", "g", "p", "l", "s")
                    if word.startswith(k) and word[len(k):].replace("-", "", 1).replace(".", "", 1).isdigit()), None)
        if word in ("raw", "rev"):
            flags.add(word)
        elif key:
            opts[key] = float(word[len(key):])
        else:
            names.append(word)
    path = find(" ".join(names))
    # Long recordings hold several shots: read no more than is needed.
    rate = sf.info(path).samplerate
    x, _ = sf.read(path, dtype="float64", always_2d=True, frames=int(rate * 9))
    x = x.mean(1)
    # Pitch is a change of speed. 1/200 steps keep the resampling ratio small.
    up, down = RATE * 200, int(rate * round(opts["p"] * 200))
    div = gcd(up, down)
    x = signal.resample_poly(x, up // div, down // div)
    if "raw" not in flags:
        x = x[max(onset(x) - RATE // 500, 0):]
    x = x[int(opts["s"] * RATE):][: int(opts["l"] * RATE)]
    if "rev" in flags:
        x = x[::-1]
    for key, kind in (("lp", "low"), ("hp", "high")):
        if opts[key]:
            x = signal.sosfilt(signal.butter(2, opts[key], kind, fs=RATE, output="sos"), x)
    x = fade(x, max(opts["fi"], 0.001), min(0.12, len(x) / RATE * 0.4))
    x *= 10 ** ((opts["g"] - loudness(x)) / 20)
    return int(opts["@"] * RATE), x


def limit(x):
    """Rounds off peaks above -1 dB. Quieter parts stay as they are."""
    knee = PEAK * 0.7
    over = np.abs(x) > knee
    x = x.copy()
    x[over] = np.sign(x[over]) * (knee + (PEAK - knee) * np.tanh((np.abs(x[over]) - knee) / (PEAK - knee)))
    return x


def mix(recipe, level):
    parts = [layer(text) for text in recipe.split("|")]
    total = np.zeros(max(at + len(x) for at, x in parts))
    for at, x in parts:
        total[at: at + len(x)] += x
    total = signal.sosfilt(signal.butter(2, 30, "high", fs=RATE, output="sos"), total)
    # Nothing audible after the last sample 50 dB below the peak.
    heard = np.nonzero(np.abs(total) > np.abs(total).max() * 0.003)[0]
    total = fade(total[: heard[-1] + 1][: int(LONGEST * RATE)], 0.0, 0.06)
    for _ in range(4):
        total = limit(total * 10 ** ((level - loudness(total)) / 20))
    return total


def make(job):
    path, recipe, level = job
    try:
        x = mix(recipe, level)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        sf.write(path, x, RATE, format="OGG", subtype="VORBIS")
        return path, len(x) / RATE, loudness(x) - level, onset(x) / RATE, ""
    except Exception as error:  # reported together at the end
        return path, 0.0, 0.0, 0.0, f"{type(error).__name__}: {error}"


def jobs(wanted):
    for fighter, moves in MOVES.items():
        if wanted and fighter not in wanted:
            continue
        for move, (weight, parts) in moves.items():
            for part, recipe in parts.items():
                ending = "" if part == "swing" else "_" + part
                yield os.path.join(OUT, "moves", fighter, move + ending + ".ogg"), recipe, LEVELS[part][weight]
        for name, (level, recipe) in SCENES.get(fighter, {}).items():
            yield os.path.join(OUT, "moves", fighter, name + ".ogg"), recipe, level
    if not wanted or "common" in wanted:
        for name, (level, recipe) in COMMON.items():
            yield os.path.join(OUT, "common", name + ".ogg"), recipe, level


def main():
    index(sys.argv[1])
    work = list(jobs(sys.argv[2:]))
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1), initializer=index, initargs=(sys.argv[1],)) as pool:
        done = list(pool.map(make, work, chunksize=4))
    failed = [d for d in done if d[4]]
    for path, length, off, start, error in done:
        name = os.path.relpath(path, OUT).replace("\\", "/")
        note = error or ("QUIET" if off < -2.5 else "") + (" LATE" if start > 0.05 and "pose" not in name else "")
        print(f"{name:52} {length:5.2f}s  {off:+5.1f} dB  onset {start:.3f}  {note}")
    print(f"{len(done) - len(failed)} sounds written, {len(failed)} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
