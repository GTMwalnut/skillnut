"""Make a rendered Short upload-ready, then prove its voice and loudness are right.

Usage:
    python finalize.py --raw out/outbound.mp4 --voice video/public/vo/outbound.wav --dest "<your Shorts folder>" --name Acme_Outbound

Writes <dest>/<name>_<seconds>s.mp4 and prints one line:
    Acme_Outbound_19s.mp4  19.40s | voice at 0.200s match 0.998 | -16.1 LUFS | h264 yuv420p tv 1080x1920 30/1

What it does and why:
  - Re-encodes to yuv420p, TV (limited) range, with faststart. Browser-rendered frames are full
    range; uploaded as-is, some players show crushed blacks or washed-out colors.
  - Finds where the voiceover sits in the final mix (cross-correlation) and how well it matches.
    Expect the offset to equal the template's lead-in (0.2 s) and the match to be 0.95 or more;
    anything else means the wrong take or a broken mix went into the render.
  - Measures integrated loudness (target about -16 LUFS; every Short in a set within about 1 dB).
"""
import argparse
import re
import subprocess
from pathlib import Path

import numpy as np


def pcm(path, sr=8000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="the Remotion render")
    ap.add_argument("--voice", required=True, help="the processed voice wav the render used")
    ap.add_argument("--dest", required=True, help="the user's working folder")
    ap.add_argument("--name", required=True, help="file name stem; the length in seconds is appended")
    ap.add_argument("--crf", default="16")
    a = ap.parse_args()

    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.raw],
                               capture_output=True, text=True).stdout)
    dst = Path(a.dest) / f"{a.name}_{round(dur)}s.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.raw,
                    "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-crf", a.crf, "-preset", "slow", "-c:a", "copy", "-movflags", "+faststart",
                    str(dst)], check=True)

    mix, vo = pcm(dst), pcm(a.voice)
    n = 1 << int(np.ceil(np.log2(len(mix) + len(vo))))
    cc = np.fft.irfft(np.fft.rfft(mix, n) * np.conj(np.fft.rfft(vo, n)), n)
    lag = int(np.argmax(cc[:len(mix)]))
    seg = mix[lag:lag + len(vo)]
    m = min(len(seg), len(vo))
    match = float(np.corrcoef(seg[:m], vo[:m])[0, 1])

    lo = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af", "ebur128", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)[-1]
    pf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                         "stream=codec_name,pix_fmt,color_range,width,height,r_frame_rate", "-of", "csv=p=0", str(dst)],
                        capture_output=True, text=True).stdout.strip().replace(",", " ")
    size_mb = dst.stat().st_size / 1e6
    flag = "" if match >= 0.95 else "   <-- LOW MATCH: check the take and the mix"
    print(f"{dst.name:34s} {dur:5.2f}s | voice at {lag / 8000:.3f}s match {match:.3f} | {lufs} LUFS | {pf} | "
          f"{size_mb:.1f} MB{flag}")


if __name__ == "__main__":
    main()
