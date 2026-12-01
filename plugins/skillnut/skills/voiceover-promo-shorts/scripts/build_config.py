"""Turn a hand-written spec plus its voiceover into a render-ready Remotion config.

Usage:
    python build_config.py --project <video-project-dir> specs/outbound.json [specs/crm.json ...]

For each spec this:
  1. speeds the voiceover up (atempo, pitch kept; default 1.08x) and normalizes it to -16 LUFS
     in two passes, writing <project>/public/vo/<id>.wav,
  2. reads the ElevenLabs character alignment, rebuilds word start/end times on the sped-up
     timeline (plus the 0.2 s lead-in the template plays before the voice),
  3. resolves every cue word in the spec to a time, so each title, chip and scene change lands
     on the word that names it,
  4. writes <project>/src/configs/<id>.json and regenerates src/configs/index.js.

Cue words are matched lowercased with punctuation stripped ("I.C.P." never matches; the script
should say "I C P", which gives the words "i", "c", "p"). A missing cue stops the run and prints
the words it searched, so a script change can never silently desync the picture.

Paths inside a spec (voice.mp3, voice.alignment, image src) are relative to the project dir;
image paths are relative to its public/ folder. See references/build-recipe.md for every field.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

VO_OFFSET = 0.2          # the template starts the voice 0.2 s in (lets the first whoosh land)
TYPE0, TYPE1 = 0.35, 1.85  # the intro URL types out between these times


def r2(x):
    return round(x, 2)


def words_of(al, tempo):
    out, cur, s, pe = [], "", None, None
    for c, b, e in zip(al["characters"], al["starts"], al["ends"]):
        if c.isspace():
            if cur:
                out.append((cur, s, pe))
                cur = ""
            continue
        if not cur:
            s = b
        cur += c
        pe = e
    if cur:
        out.append((cur, s, pe))
    return [(re.sub(r"[^a-z0-9']", "", w.lower()), s / tempo + VO_OFFSET, e / tempo + VO_OFFSET) for w, s, e in out]


def find(ws, key, start=0, what=""):
    key = key.lower()
    for i in range(start, len(ws)):
        if ws[i][0] == key:
            return i
    raise SystemExit(f"cue '{key}' ({what}) not found after word {start}: {[w for w, _, _ in ws[start:]]}")


def render_voice(src, dst, tempo):
    """Two-pass loudnorm after atempo, so the measured loudness is the loudness we ship."""
    meas = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
         f"atempo={tempo},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    d = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
          f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-af",
                    f"atempo={tempo},{ln},aresample=48000", "-c:a", "pcm_s16le", str(dst)], check=True)


def default_proof_frame(proof):
    """Pan window for the proof page when the spec gives none: keep the first highlight in view."""
    hs = proof.get("highlights") or []
    if not hs:
        return {"x": 0, "y": 0, "w": proof.get("cssW", 900)}, {"x": 0, "y": 0, "w": proof.get("cssW", 900)}
    b = hs[0]["box"]
    right = b["x"] + b["w"] + 40
    return ({"x": 40, "y": 150, "w": max(650, right - 40)},
            {"x": 50, "y": 150, "w": max(600, right - 50)})


def build(project, spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    sid = spec["id"]
    if not re.fullmatch(r"[A-Za-z0-9-]+", sid):
        raise SystemExit(f"id '{sid}': use letters, digits and hyphens only (Remotion composition id)")
    tempo = float(spec.get("tempo", 1.08))

    mp3 = project / spec["voice"]["mp3"]
    al = json.loads((project / spec["voice"]["alignment"]).read_text(encoding="utf-8"))
    render_voice(mp3, project / "public" / "vo" / f"{sid}.wav", tempo)
    ws = words_of(al, tempo)

    # Steps and their chips
    steps = []
    pos = find(ws, spec["listAfterCue"], 0, "listAfterCue")
    for st in spec["steps"]:
        i = find(ws, st["cue"], pos + 1, f"step '{st['title']}'")
        pos = i
        chips, seen = [], {}
        for name, key in st["chips"]:
            j = find(ws, key, i, f"chip '{name}'")
            k = seen.get(j, 0)
            seen[j] = k + 1                      # chips on the same word are staggered 0.1 s
            chips.append([name, r2(ws[j][1] + 0.1 * k)])
        steps.append(dict(at=r2(ws[i][1]), title=st["title"], label=st["label"], chips=chips))
    last_chip = max((a for s in steps for _, a in s["chips"]), default=steps[-1]["at"] if steps else 0)

    T = dict(type0=TYPE0, type1=TYPE1)
    T["free"] = r2(max(ws[find(ws, spec["hookSubCue"], 0, "hookSubCue")][1], TYPE1 + 0.45)) \
        if spec.get("hookSubCue") else r2(TYPE1 + 0.45)
    T["s2"] = r2(steps[0]["at"] - 0.12)
    if spec.get("preHook"):
        T["hook"] = r2(ws[find(ws, spec["preHookEndCue"], 0, "preHookEndCue")][1] - 0.05)

    contrast = spec.get("contrast")
    s3_cue = contrast["cue"] if contrast else spec["proof"]["cue"]
    i3 = find(ws, s3_cue, pos + 1, "contrast.cue" if contrast else "proof.cue")
    T["s3"] = r2(max(ws[i3][1] - 0.1, last_chip + 0.35))
    if contrast:
        iS = find(ws, contrast["strikeCue"], i3, "contrast.strikeCue")
        T["strike"] = r2(ws[iS][1])
        i4 = find(ws, contrast["endCue"], iS + 1, "contrast.endCue")
        T["s4"] = r2(ws[i4][1] - 0.08)
    else:
        i4 = i3
        T["s4"] = T["s3"]
        T["strike"] = T["s3"]

    end = spec["end"]
    if end.get("cue"):
        T["end"] = r2(ws[find(ws, end["cue"], i4, "end.cue")][1] - 0.1)
    else:
        T["end"] = r2(ws[-1][2] + 0.35)

    ov = spec.get("overlay")
    if ov:
        ia = find(ws, ov["cue"], i4 + 1, "overlay.cue")
        T["money"] = r2(ws[ia][1])
        T["moneyLand"] = r2(ws[find(ws, ov["landCue"], ia, "overlay.landCue")][1])
        T["tag"] = r2(ws[find(ws, ov["tagCue"], ia, "overlay.tagCue")][1]) if ov.get("tagCue") else T["moneyLand"]
        if T["moneyLand"] <= T["money"]:
            raise SystemExit("overlay.landCue must be spoken after overlay.cue")
    else:
        # unused without an overlay, but interpolations still need increasing ranges
        T["money"] = T["end"]
        T["moneyLand"] = r2(T["end"] + 0.5)
        T["tag"] = r2(T["end"] + 0.6)
    T["url0"] = r2(T["end"] + 0.15)
    T["url1"] = r2(T["url0"] + 0.8)
    T["total"] = round(max(ws[-1][2] + 1.05, T["end"] + 2.25), 1)

    proof = dict(spec["proof"])
    proof.pop("cue", None)
    if "from" not in proof or "to" not in proof:
        proof["from"], proof["to"] = default_proof_frame(proof)
    proof.setdefault("cssW", 900)
    intro = dict(spec["intro"])
    intro.setdefault("cssW", 900)

    out = dict(
        id=sid, vo=f"vo/{sid}.wav", voOffset=VO_OFFSET, brand=spec.get("brand"),
        kicker=spec.get("kicker"), preHook=spec.get("preHook"), hook=spec["hook"], hookSub=spec.get("hookSub"),
        intro=intro, badge=spec["badge"], n=spec.get("n", sum(len(s["chips"]) for s in steps)),
        unit=spec.get("unit", ""), counter=spec.get("counter", True), steps=steps,
        contrast=({k: contrast[k] for k in ("title", "file", "lines")} if contrast else None),
        proof=proof,
        overlay=({k: v for k, v in ov.items() if not k.endswith("Cue") and k != "cue"} if ov else None),
        end={k: v for k, v in end.items() if k != "cue"}, T=T)
    cfg_dir = project / "src" / "configs"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    (cfg_dir / f"{sid}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{sid:14s} voice ends {ws[-1][2]:.2f}s | total {T['total']}s | steps at {[s['at'] for s in steps]} | "
          f"s3 {T['s3']} s4 {T['s4']} overlay {T['money'] if ov else '-'} end {T['end']}")


def write_index(project):
    cfg_dir = project / "src" / "configs"
    files = sorted(p for p in cfg_dir.glob("*.json"))
    lines = ["// Generated by scripts/build_config.py. Do not edit by hand."]
    names = []
    for n, p in enumerate(files):
        lines.append(f"import c{n} from './{p.name}';")
        names.append(f"c{n}")
    lines.append(f"export default [{', '.join(names)}];")
    (cfg_dir / "index.js").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="the Remotion project folder (copied from template/)")
    ap.add_argument("specs", nargs="+")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    for sp in a.specs:
        build(project, sp)
    write_index(project)


if __name__ == "__main__":
    main()
