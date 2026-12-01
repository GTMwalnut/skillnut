"""A strip of frames from a Short, to check every beat at a glance before anyone else sees it.

Usage:
    python contact_sheet.py out/outbound.mp4 preview/outbound.jpg --config video/src/configs/outbound.json
    python contact_sheet.py Acme_Outbound_19s.mp4 preview/outbound.jpg --n 8

With --config, frames are taken just after each beat lands (hook, each step, contrast strike,
proof, overlay, end card, last frame), which is where layout bugs show up. Without it, --n frames
are spread evenly. Each tile is stamped with its time.
"""
import argparse
import io
import json
import subprocess

from PIL import Image, ImageDraw


def beat_times(cfg):
    T, st = cfg["T"], cfg["steps"]
    ts = [0.9]
    if cfg.get("preHook"):
        ts.append(T["hook"] + 0.6)
    ts += [T["free"] + 0.5]
    ts += [s["at"] + 0.5 for s in st]
    if cfg.get("contrast"):
        ts.append(T["strike"] + 0.4)
    ts.append(T["s4"] + 0.9)
    if cfg.get("overlay"):
        ts.append(T["moneyLand"] + 0.5)
    ts += [T["end"] + 1.6, T["total"] - 0.1]
    return ts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--config")
    ap.add_argument("--n", type=int, default=8)
    a = ap.parse_args()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video],
                               capture_output=True, text=True).stdout)
    if a.config:
        ts = beat_times(json.load(open(a.config, encoding="utf-8")))
    else:
        ts = [dur * (i + 0.5) / a.n for i in range(a.n)]
    ts = [min(max(0.0, s), dur - 0.05) for s in ts]
    tiles = []
    for s in ts:
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s:.2f}", "-i", a.video, "-frames:v", "1",
                              "-vf", "scale=324:576", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        im = Image.open(io.BytesIO(png)).convert("RGB")
        ImageDraw.Draw(im).text((8, 550), f"{s:.1f}s", fill=(255, 255, 0))
        tiles.append(im)
    sheet = Image.new("RGB", (324 * len(tiles), 576), "black")
    for i, im in enumerate(tiles):
        sheet.paste(im, (324 * i, 0))
    sheet.save(a.out, quality=85)
    print(a.out, [round(x, 1) for x in ts])


if __name__ == "__main__":
    main()
