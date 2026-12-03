#!/usr/bin/env python3
"""Pack Tight Lines' sounds from the private kralnu-vault into audio/v1/*.pak.

Why packs: most of these sounds are paid (GameDev Market / Humble licence), which lets
them ship inside the game but not as loose, downloadable files. So they are bundled
into scrambled .pak files that only the game knows how to read. (A determined person
can always pull audio out of any game; this stops the repo or website handing out
the original files.)

Pack format: b"TLPK" + uint32 LE index length + JSON index + data, then everything after
the 4-byte magic XORed with KEY. The index maps name -> [offset, length, gain].
gain levels each sound to a common loudness so the code can set volumes by feel.

Usage (needs ffmpeg/ffprobe):  python3 tools/build-audio.py ../kralnu-vault/kits/tight-lines
"""
import json, os, re, struct, subprocess, sys

KEY = b"TightLines-Kralnu"
SRC = sys.argv[1] if len(sys.argv) > 1 else "../kralnu-vault/kits/tight-lines"
OUT = os.path.join(os.path.dirname(__file__), "..", "audio", "v1")

# name in game : (file in kit, kind). kind sets the loudness target.
SFX = {
    "click": ("rewards-ui/ui_click.ogg", "hit"),
    "coin": ("rewards-ui/coin.ogg", "hit"),
    "fill": ("rewards-ui/fish_bucks_fill.ogg", "hit"),
    "bag": ("rewards-ui/bag_drop.ogg", "hit"),
    "levelup": ("rewards-ui/level_up.ogg", "hit"),
    "bonus": ("rewards-ui/success_bonus.ogg", "hit"),
    "plop": ("water/cast_plop.ogg", "hit"),
    "flap": ("water/fish_out_of_water.ogg", "hit"),
    "splashS": ("water/small_splash.ogg", "hit"),
    "splashL": ("water/big_splash_light.ogg", "hit"),
    "splashM": ("water/big_splash_heavy.ogg", "hit"),
    "splashD": ("water/big_splash_dive.ogg", "hit"),
    "bubbles": ("water/bubbles.ogg", "hit"),
    "creak": ("water/dock_creak.ogg", "hit"),
    "paddle": ("water/boat_paddle.ogg", "hit"),
    "lakeLoop": ("water/lake_water_loop.ogg", "loop"),
    "rainLoop": ("water/rain_loop.ogg", "loop"),
    "seaLoop": ("water/seaside_loop.ogg", "loop"),
    "birdsLoop": ("nature/birds_loop.ogg", "loop"),
    "rainForest": ("nature/rain_birds_forest.ogg", "loop"),
}
MUSIC = ["menu_theme", "lake_day", "river", "evening", "storm", "town", "big_catch_tension"]
TARGET = {"hit": -2.0, "loop": -26.0, "music": -21.0}  # hit = peak dB, loop/music = mean dB


def levels(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    mean = float(re.search(r"mean_volume: (-?[\d.]+)", r).group(1))
    peak = float(re.search(r"max_volume: (-?[\d.]+)", r).group(1))
    return mean, peak


def gain_for(path, kind):
    mean, peak = levels(path)
    db = TARGET[kind] - (peak if kind == "hit" else mean)
    db = min(db, -peak - 0.5)  # never push a sound past clipping
    return round(10 ** (db / 20), 3)


def write_pak(name, entries):
    index, blob = {}, b""
    for key, path, kind in entries:
        data = open(path, "rb").read()
        index[key] = [len(blob), len(data), gain_for(path, kind)]
        blob += data
    head = json.dumps(index, separators=(",", ":")).encode()
    body = struct.pack("<I", len(head)) + head + blob
    body = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(body))
    out = os.path.join(OUT, name)
    open(out, "wb").write(b"TLPK" + body)
    print(f"{name}: {len(entries)} sounds, {os.path.getsize(out)//1024} KB")


os.makedirs(OUT, exist_ok=True)
write_pak("sfx.pak", [(k, os.path.join(SRC, f), kind) for k, (f, kind) in SFX.items()])
for m in MUSIC:
    write_pak(f"m_{m}.pak", [(m, os.path.join(SRC, "music", m + ".ogg"), "music")])
