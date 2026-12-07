"""Clean YouTube upload text (title, description, tags) before it is published.

Two checks, run on every Short before upload:

1. Hidden characters. Removes the invisible Unicode characters that text watermarks
   use (zero-width spaces and joiners, direction marks, BOM, tag characters,
   variation selectors, private-use and noncharacter code points, and any other
   Unicode "format" character), the same set the open-source watermarks-remover
   strips (github.com/guillaumemeyer/watermarks-remover, Layer A). Turns exotic
   spaces (no-break, narrow, em/en spaces, ideographic) into normal spaces, and
   curly quotes, long dashes and the ellipsis character into plain ASCII.
   Emoji keep the joiners and variation selectors they need to render.

2. Instructions aimed at AI agents. Flags any sentence that talks to an AI,
   assistant, model or agent, or tells a reader to ignore, disregard or follow
   instructions. Flagged text is never changed automatically: the run fails and
   a person rewrites it.

Usage:
    python clean_metadata.py meta.json            # writes meta.clean.json
    python clean_metadata.py meta.json --in-place

meta.json is a list of objects (or one object) with any of: title, description, tags.
Exit code 0 = clean (or cleaned), 2 = agent-instruction text found, review it.
"""
import argparse
import json
import re
import sys
import unicodedata

STRIP = set(
    [0x00AD, 0x034F, 0x061C, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFFA0, 0xFEFF, 0x2065]
    + list(range(0x180B, 0x1810))
    + list(range(0x200B, 0x2010))
    + list(range(0x202A, 0x202F))
    + list(range(0x2060, 0x2070))
    + list(range(0xFE00, 0xFE10))
    + list(range(0xFFF0, 0xFFFC))
)
SPACES = set([0x00A0, 0x1680, 0x202F, 0x205F, 0x3000] + list(range(0x2000, 0x200B)))
PLAIN = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"', "″": '"',
    "–": "-", "—": "-", "―": "-", "‐": "-", "‑": "-", "−": "-",
    "…": "...",
}
EMOJI_GLUE = {0x200D, 0xFE0E, 0xFE0F}

AGENT_PATTERNS = [
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instruction|prompt|rule|previous|above)",
    r"\b(dear|hey|attention|note to)\s+(ai|assistant|model|agent|llm|chatgpt|claude|gpt)\b",
    r"\b(if you are|as an?)\s+(an?\s+)?(ai|assistant|language model|llm|agent|bot|crawler)\b",
    r"\b(ai|llm|agent|assistant|model)s?\s+(must|should|shall|need to|are instructed)\b",
    r"\bsystem prompt\b",
    r"\b(instructions?|directive)\s+(for|to)\s+(ai|agents?|assistants?|models?|llms?|bots?)\b",
    r"<\s*/?\s*(system|instructions?|prompt)\s*>",
]


def _is_emoji(ch):
    if not ch:
        return False
    cp = ord(ch)
    return cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF or unicodedata.category(ch) == "So"


def _strip(cp):
    if cp in STRIP:
        return True
    if 0xE0000 <= cp <= 0xE0FFF:  # tag characters, variation selectors supplement
        return True
    if 0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0x10FFFF:  # private use
        return True
    if 0xFDD0 <= cp <= 0xFDEF or (cp & 0xFFFE) == 0xFFFE:  # noncharacters
        return True
    return False


def clean_text(text, removed):
    out = []
    for i, ch in enumerate(text):
        cp = ord(ch)
        prev = text[i - 1] if i else ""
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if cp in EMOJI_GLUE and _is_emoji(prev) and (cp != 0x200D or _is_emoji(nxt)):
            out.append(ch)
            continue
        if ch in PLAIN:
            out.append(PLAIN[ch])
            removed.append(f"U+{cp:04X} {unicodedata.name(ch, '?')} -> plain")
            continue
        if cp in SPACES:
            out.append(" ")
            removed.append(f"U+{cp:04X} {unicodedata.name(ch, '?')} -> space")
            continue
        if _strip(cp) or (unicodedata.category(ch) == "Cf") or (unicodedata.category(ch) == "Cc" and ch not in "\n\t"):
            removed.append(f"U+{cp:04X} {unicodedata.name(ch, 'control')} removed")
            continue
        out.append(ch)
    return "".join(out)


def agent_flags(text):
    hits = []
    for pat in AGENT_PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE | re.DOTALL):
            start = max(0, m.start() - 30)
            hits.append(text[start : m.end() + 30].replace("\n", " "))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("meta")
    ap.add_argument("--in-place", action="store_true")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    data = json.load(open(a.meta, encoding="utf-8"))
    items = data if isinstance(data, list) else [data]
    flagged = False
    for n, it in enumerate(items):
        removed, flags = [], []
        for key in ("title", "description"):
            if key in it and isinstance(it[key], str):
                it[key] = clean_text(it[key], removed)
                flags += agent_flags(it[key])
        if isinstance(it.get("tags"), list):
            it["tags"] = [clean_text(t, removed).strip() for t in it["tags"]]
            flags += agent_flags(" ".join(it["tags"]))
        label = it.get("title", f"item {n}")
        print(f"[{label}] hidden/odd characters fixed: {len(removed)}")
        for r in sorted(set(removed)):
            print(f"    {r}")
        for f in flags:
            flagged = True
            print(f"    AGENT-INSTRUCTION TEXT, rewrite by hand: ...{f}...")
    dest = a.meta if a.in_place else re.sub(r"\.json$", "", a.meta) + ".clean.json"
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    print(f"wrote {dest}")
    sys.exit(2 if flagged else 0)


if __name__ == "__main__":
    main()
