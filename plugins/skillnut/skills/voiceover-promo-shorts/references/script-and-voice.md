# Script and voice (step by step)

Everything behind Stage 3 and the voice half of Stage 4.

## 1. The fact sheet comes first

Before a script exists, list every fact the series may use, with its source:

| Fact | Value | Source |
|---|---|---|
| Playbooks in the repo | 24 | README table, and 24 folders under /playbooks |
| Prospecting playbooks | 11 | README section "Prospecting" |
| Longest playbook | migration-playbook, 912 lines | GitHub file header |
| Client result | 40 meetings in a month | the user, in chat |

A number that is not on this sheet does not go in a script, a title or a description. Results such as pipeline, revenue, meetings or hours saved come from the user, never from inference.

## 2. Writing each script

**Shape** (15 to 20 seconds, 45 to 60 words):

1. Hook with the number, or a question, or a real detail (0 to 2 s).
2. Where it lives ("free on GitHub", "live in the app today").
3. The list: three to five steps, each starting with its own verb, naming the items.
4. Optional contrast: one short line that dismisses the generic alternative ("We didn't write these at a desk").
5. The ending, which differs per Short: a result (only where it belongs), a productivity line, or a concrete fact about the thing.
6. Optional call to action, if the end card's link needs saying ("Search Acme Playbooks on GitHub").

**Example (dummy):**

> Eleven of our prospecting playbooks are free on GitHub. Build your account list, find the right people, check every email, write the first line, and book the meeting. We ran them for a client last quarter and booked forty meetings in a month.

58 words, about 290 credits, about 17 seconds after the speed-up.

**Write for the ear:**

- Acronyms as letters with spaces: "I C P", "G T M", "A I", "C R M" (or keep "CRM" if the voice reads it well; check with Whisper). The spaces also make the letters separate cue words.
- Numbers as words: "fifteen", "a hundred million", "thirteen hundred". Cue words then match what the alignment returns.
- Product names the voice fumbles get a phonetic spelling: "n eight n" for n8n, "Rev Ops" for RevOps.
- Avoid words that sound like other words in a fast read: "cut" was once heard as "got". Prefer a word that can't be misheard.
- Short sentences. One idea per sentence. Commas where a breath should go.

**Humanize.** Run each script through the humanizer pass (or apply its rules): no sales words ("powerful", "seamless", "game-changing"), no forced groups of three, no "not just X but Y", no long dashes, no stock openers ("New from Acme:", "Introducing"), no generic positive ending. Then read it aloud once in your head at speaking pace.

**Vary the series.** Lay the five openers and five endings side by side before showing the user. If two start the same way or end on the same kind of claim, rewrite one.

## 3. Planning the cue words

Every beat in the video is triggered by a word. Mark them while writing; the spec needs them.

| Beat | Cue | Rule |
|---|---|---|
| "Free on GitHub" line under the hook | `hookSubCue` | usually "free" |
| Pre-hook replaced by the hook | `preHookEndCue` | first word after the question |
| Start of the list | `listAfterCue` | the noun in the hook ("playbooks"); steps are searched after it |
| Each step | `cue` | the step's first verb, distinct from every other step's |
| Each item chip | the word that names it | the chip pops on that word; two chips on one word stagger 0.1 s |
| Contrast card | `cue`, `strikeCue`, `endCue` | first word of the line, the word that gets struck, first word after it |
| Proof (no contrast) | `cue` | first word of the proof sentence |
| Overlay | `cue`, `landCue`, `tagCue` | where the overlay appears, where the number lands, where the small line appears |
| End card | `end.cue` (optional) | start of a spoken call to action; without it, the end card follows the voice |

Cues are matched lowercased with punctuation removed, searched forward from the previous beat, so a word used twice ("we ... we") resolves to the right one by order.

## 4. ElevenLabs setup

- **Key:** the user adds `ELEVENLABS_API_KEY=...` to `.env.local` in their working folder (and to `.gitignore`). The script loads it with `--env-file`. Never ask for the key in chat, never print it, never write it into code.
- **Voice:** a voice name from the user's ElevenLabs voice library. A cloned voice is made by the user in ElevenLabs (Instant Voice Clone, a minute or two of clean speech) from their own voice or with the speaker's consent.
- **Model:** `eleven_v4` gave the closest clone and the most natural read. `eleven_multilingual_v2` is the fallback if a model is unavailable on the plan. Flash and turbo models are cheaper per character and sound flatter; use them only for drafts if the user asks.
- **Settings:** stability 0.45, similarity 0.8, text normalization on. Raise stability if takes come out uneven; lower it for more expression.

## 5. Credits

- About one credit per character on the v3/v4 and multilingual models. A 300-character script is about 300 credits. Every retake costs the same again.
- Check first, at no cost: `python voiceover.py --usage` (used, limit, left) and `--dry-run` (voice found, estimate).
- Generate with `--max-credits` set to what is left of the job budget, so the script refuses a take that would pass it.
- After each take, tell the user: billed for this take, running total for the job, budget left.
- One take per Short unless a check fails. No speculative "let's hear a second version" takes without a yes.

## 6. Generating and checking a take

```
python scripts/voiceover.py --env-file .env.local --voice "Dana" --text-file vo/prospecting.txt \
    --out-dir video/vo --name prospecting --max-credits 400
python scripts/whisper_check.py --script vo/prospecting.txt video/vo/prospecting.mp3
```

The first writes `prospecting.mp3` and `prospecting.alignment.json` (per-character start and end times). The second transcribes locally and lists words it heard that the script doesn't contain, ignoring digits and spelled-out acronyms.

**When a take fails the check:**

- A misheard word: change the word in the script (not just its spelling) and re-voice, after telling the user the cost.
- A name read wrong: try a phonetic spelling, check with a dry run of a short test sentence first if the budget is tight (a 40-character test costs 40 credits).
- An odd pause or emphasis: usually a comma or a missing one. Fix the punctuation, re-voice.

**Never splice two takes.** The voice's tone and room shift between takes and the join is audible. A changed line means a new take of the whole Short.
