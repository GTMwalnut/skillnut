"""Transcribe voiceovers or finished Shorts locally, to catch words the voice got wrong.

Usage:
    python whisper_check.py vo/outbound.mp3 vo/crm.mp3
    python whisper_check.py --script vo/outbound.txt vo/outbound.mp3

Text-to-speech can mispronounce a product name, read "ICP" as a word, or say a word so it
sounds like another ("cut" heard as "got"). A listener hears what Whisper hears, so compare
the transcript with the script. With --script, words in the transcript that are not in the
script are listed. Free and offline (faster-whisper, small.en on CPU); no credits spent.
"""
import argparse
import re
import subprocess

import numpy as np
from faster_whisper import WhisperModel


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def script_vocab(text):
    """Script words, plus runs of spelled letters joined ("I C P" is heard as "icp")."""
    ws = words(text)
    vocab = set(ws)
    run = []
    for w in ws + [""]:
        if len(w) == 1 and w.isalpha():
            run.append(w)
            continue
        if len(run) > 1:
            vocab.add("".join(run))
        run = []
    return vocab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--script", help="the script text file, to list words heard that it does not contain")
    ap.add_argument("--model", default="small.en")
    a = ap.parse_args()
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    script_words = script_vocab(open(a.script, encoding="utf-8").read()) if a.script else None
    for p in a.files:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                             capture_output=True).stdout
        audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        segs, _ = model.transcribe(audio, beam_size=5)
        text = " ".join(s.text.strip() for s in segs)
        print(f"== {p}\n   {text}")
        if script_words is not None:
            # digits are skipped: the script spells numbers out ("fifteen"), Whisper writes "15"
            odd = [w for w in words(text) if w not in script_words and not any(c.isdigit() for c in w)]
            print(f"   heard but not in script: {odd if odd else 'none'}")


if __name__ == "__main__":
    main()
