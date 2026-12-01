"""Generate a voiceover with ElevenLabs, plus per-character timings for syncing the picture.

Usage:
    python voiceover.py --usage [--env-file .env.local]
        Print credits used and the plan limit. Costs nothing.
    python voiceover.py --voice "Prashant" --text-file vo/outbound.txt --out-dir vo --name outbound --dry-run
        Check the voice exists and print the estimated cost. Costs nothing.
    python voiceover.py --voice "Prashant" --text-file vo/outbound.txt --out-dir vo --name outbound --max-credits 400
        Generate <name>.mp3 and <name>.alignment.json. Refuses if the estimate is over --max-credits.

The API key is read from ELEVENLABS_API_KEY, loaded from --env-file (default: .env.local in the
current folder). The key is never printed, logged or written anywhere by this script.

Credits: the multilingual and v3/v4 models bill about one credit per character of text sent
(flash and turbo models bill less). The script reports the characters billed from the response
header and the account's used/limit before and after, so the running total is always known.
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path


def load_key(env_file):
    try:
        from dotenv import load_dotenv
    except ImportError:
        sys.exit("pip install python-dotenv elevenlabs")
    p = Path(env_file)
    if p.exists():
        load_dotenv(p)
    if not os.environ.get("ELEVENLABS_API_KEY"):
        sys.exit(f"ELEVENLABS_API_KEY is not set (looked in the environment and {p}). "
                 "Ask the user to add it to that file themselves; never ask for the key in chat.")


def usage(client):
    sub = client.user.subscription.get()
    return sub.character_count, sub.character_limit


def find_voice_id(client, name):
    names = []
    for v in client.voices.get_all(show_legacy=False).voices:
        names.append(v.name)
        if v.name.strip().lower() == name.strip().lower():
            return v.voice_id
    sys.exit(f'No voice named "{name}" in this ElevenLabs account. Voices found: {", ".join(names)}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env-file", default=".env.local")
    ap.add_argument("--usage", action="store_true", help="print credits used/limit and exit")
    ap.add_argument("--voice", help="voice name as shown in the ElevenLabs voice library")
    ap.add_argument("--model", default="eleven_v4",
                    help="model id; eleven_v4 is the most natural, eleven_multilingual_v2 is the safe fallback")
    ap.add_argument("--text-file")
    ap.add_argument("--out-dir")
    ap.add_argument("--name", default="vo")
    ap.add_argument("--stability", type=float, default=0.45)
    ap.add_argument("--similarity", type=float, default=0.8)
    ap.add_argument("--dry-run", action="store_true", help="check voice and estimate cost, generate nothing")
    ap.add_argument("--max-credits", type=int, help="refuse if the estimate is above this")
    a = ap.parse_args()

    load_key(a.env_file)
    from elevenlabs import ElevenLabs, VoiceSettings
    client = ElevenLabs()

    used, limit = usage(client)
    if a.usage:
        print(f"credits used {used:,} of {limit:,} this period ({limit - used:,} left)")
        return
    if not (a.voice and a.text_file and a.out_dir):
        ap.error("--voice, --text-file and --out-dir are required unless --usage")

    text = Path(a.text_file).read_text(encoding="utf-8").strip()
    estimate = len(text)
    voice_id = find_voice_id(client, a.voice)
    print(f'voice "{a.voice}" found | model {a.model} | {len(text.split())} words, {estimate} characters '
          f"(about {estimate} credits) | account {used:,}/{limit:,} used")
    if a.max_credits is not None and estimate > a.max_credits:
        sys.exit(f"estimate {estimate} is over --max-credits {a.max_credits}; nothing generated")
    if estimate > limit - used:
        sys.exit("not enough credits left this period; nothing generated")
    if a.dry_run:
        return

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw = client.text_to_speech.with_raw_response.convert_with_timestamps(
        voice_id=voice_id,
        text=text,
        model_id=a.model,
        output_format="mp3_44100_128",
        apply_text_normalization="on",
        voice_settings=VoiceSettings(stability=a.stability, similarity_boost=a.similarity),
    )
    res = raw.data
    (out / f"{a.name}.mp3").write_bytes(base64.b64decode(res.audio_base_64))
    al = res.alignment
    (out / f"{a.name}.alignment.json").write_text(json.dumps({
        "text": text,
        "characters": al.characters,
        "starts": al.character_start_times_seconds,
        "ends": al.character_end_times_seconds,
    }, indent=1), encoding="utf-8")

    billed = raw.headers.get("x-character-count", "?")
    used_after, _ = usage(client)
    print(f"wrote {out / (a.name + '.mp3')} ({al.character_end_times_seconds[-1]:.2f}s) | "
          f"billed {billed} characters | account {used_after:,}/{limit:,} used "
          f"(this take: {used_after - used:,})")


if __name__ == "__main__":
    main()
