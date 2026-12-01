# Always-on guardrails for an automated pipeline (Pipeline mode)

Load this when leads reach live campaigns with no person in between: an n8n flow, a scheduled routine or a script that pushes into the email and LinkedIn tools every day. The five modules in the main file check one list before one send. This file puts the same checks in front of every push, audits the campaigns already running, and handles the day something slips through.

Three jobs, run alone or together:

| Job | What it does |
|---|---|
| P1 | **Design and install the gates** in the pipeline. Built and tested before it touches a live flow |
| P2 | **Audit live campaigns** against the rules. Read-only until the owner approves the fixes |
| P3 | **Incident.** Something already went out wrong: contain it, find everyone affected, fix the gate, re-add the right people correctly |

If the owner says something already went out wrong ("competitors got our email", "leads say 'your team'"), skip the menu and start P3, Step 1.

## The rules that make this safe

- **Fail closed.** When a gate cannot decide (a lookup failed, the verifier is out of credits, the company is unknown), the lead is held, never sent. A held lead costs a day; a wrong send costs the account.
- **Every push path gets the same gates.** The real-time flow, the backfill script, the outage replay and the manual CSV import. Most leaks come from the side door, not the main pipeline.
- **Never print an API key,** and never write key values into workflow exports, logs or messages.
- **Back up a workflow before changing it,** and diff after.
- **Stop or pause, never delete,** when cleaning live campaigns. Deletion loses the history of why someone was stopped.
- **Do only what was asked.** Report a copy problem; change copy only when the owner says so.

This mode is the one place this skill writes to the outreach tools (stops, pauses, field fixes), and every write needs the owner's go.

## Setup asks

1. The job: P1, P2 or P3.
2. Every way leads reach the campaigns: n8n workflows, scripts, routines and manual imports.
3. The tools: email tool, LinkedIn tool, verifier, and where the keys live (labels only).
4. The rule sources: competitor list, do-not-contact list, ICP document (countries, sizes, titles), banned copy lines.
5. For P3 only: what went wrong, and roughly when it started.

## Recon (read-only, before any job)

1. Check each key with the lightest read.
2. Map every push path: for each, which fields arrive, which gates already exist, and which do not. Missing fields matter most: a source that sends no company or domain silently passes every company-based gate.
3. List live campaigns per tool with lead counts.
4. Report as a table (push path, fields present, gates present, gaps). For example: "Your real-time flow checks competitors on company name only; the backfill script has no gates at all; manual imports skip verification."

## P1 - Design and install

**Rules.** Build `_Guardrails.md` with the owner, gate by gate (see "The gates" below). Ask in small batches and propose the default for each. Show the finished rule set as a table and get one approval. Where the owner already has rules from a run of the main modules (overrides, keep-list, known domains, blocked lists), reuse them.

**Gate code.** Write one shared gate function (JavaScript for n8n Code nodes, plus a Python twin for scripts and audits) that takes a lead and returns `pass`, `hold` or `drop` with one reason. One function, reused in every path, so the rules never drift between paths.

**Test.** Build a test file of real edge cases and show the results table. Every case must land where the rules say:

- a competitor employee with a blank company but a competitor email domain;
- "Stealth Startup";
- a company name with a tagline ("Acme Inc. | We're hiring");
- a company whose email domain differs from its website (acmehq.com vs acmeapp.com);
- a dotted brand name;
- a country spelled two ways;
- a verifier timeout.

**Install.** Back up each workflow. Insert the gate before every node that creates a lead, in every path. Held leads go to a hold sheet with the reason; dropped leads go to a drop log. Run one real batch with pushes disabled, compare the pass, hold and drop counts with the audit, then turn pushes on with the owner's go. Model report (illustrative numbers):

> Gates installed in 3 workflows and 2 scripts. Dry run on yesterday's 200 leads: 160 pass, 25 held (18 unknown company, 7 verifier timeouts), 15 dropped (8 competitor by email domain, 4 outside your countries, 3 do-not-contact). Before the gates, all 200 would have gone out.

## P2 - Audit live campaigns

1. **Scan.** Pull every lead in every running and draft campaign, with the copy variables. Run the same gate function on each, plus the copy checks below.
2. **Review.** Show violations grouped by gate, with counts per campaign, and how many have already been sent something. Hold name-only matches for the owner.
3. **Fix.** On approval: stop or pause the violators (only those still in sequence), fix normalizable fields in place where the tool allows (a company name, a broken variable), and read back to verify.

Emails already sent cannot be changed. Say so, and list them.

## P3 - Incident

1. **Contain first, before any analysis.** Pause or stop the affected campaigns' new sends, or the specific leads if they are already known. Disable the push path that caused it.
2. **Blast radius.** Find every lead that came through the faulty path in the window. For each: which gates it would fail now, and whether anything was already sent (email, invite, message).
3. **Root cause.** Usually one of four:
   - a source that dropped fields (a replay or backfill built without company or domain);
   - a gate that checked only one field (company name but not email domain);
   - a patch matched on a field that can be blank, so one person's copy was written onto another;
   - a path that never had the gate.
4. **Fix the gate,** add the incident as a test case, and re-run the test file.
5. **Re-add correctly.** People who should get outreach are re-added with their own resolved company and fresh copy. Never re-activate a paused lead without re-running the gates.
6. **Log.** `_Incidents.md`: what happened, count affected, count already contacted, the fix, the test added. Write the lesson into `_Guardrails.md`.

## Unattended audit (scheduled run)

Run the P2 scan weekly with the saved rules. Auto-fix only zero-risk items: stop a lead that fails the competitor or do-not-contact gate and has not been contacted yet. Everything else goes to `_Audit Exceptions (<date>).csv` and a short chat summary. Never edit copy unattended.

## The gates (in order; the first failure wins)

1. **Company known.** Blank, or a placeholder, means unknown. Placeholders: your team, your company, unknown, n/a, none, tbd, confidential, undisclosed, private, self-employed, freelance, independent, consultant, there, company, startup, student, open to work, and anything containing "stealth". Try to resolve first (the intent tool's account record, then the email domain). Still unknown means **hold**. Never fill copy with a fallback like "your team".
2. **Competitor and adjacent vendor.** Check the company name, the company domain **and the email domain** against the list. A blank company field must not let a competitor email domain through.
3. **Do-not-contact.** Company names, domains, person emails, LinkedIn slugs. The same list must also live in each tool's own blocklist (the sequencer's domain blacklist, paused in the LinkedIn tool), so a manual push is caught too.
4. **Same organization.** Email domain against company domain, using the same-business rules of the main file (Identity, Check C). Do not require an exact match: treat as the same organization when the registrable roots match after stripping prefixes (get, try, use, join) and suffixes (hq, app, inc, labs, ai, io), or the email root contains the company slug, its first distinctive word (4 or more letters, not generic) or its acronym. A clear mismatch means the email is from a previous employer: hold.
5. **Country.** An allowlist with spelling variants (England, Scotland and Wales for the UK; Czechia and Czech Republic; Turkiye and Turkey). Person country first, else company country.
6. **Region by signal and channel.** Example pattern: in markets with strict cold-email expectations, email only when the signal is first-party (the user's own site, docs or product); for other signals, LinkedIn only and only for senior leaders; everyone else, nothing. A person skipped on both channels must not be written to the dedupe log, so a later first-party signal can still reach them.
7. **Title and seniority,** optionally by country and company size (for example individual-contributor titles only at companies under a size cap in one country; some titles never anywhere).
8. **Email verification, fail closed.** Only valid (and valid catch-all, if the owner allows) go to email. A verifier error, a timeout or zero credits means hold, never pass. Personal addresses go LinkedIn only.
9. **Cooldown and dedupe.** Already live in any campaign, contacted inside the cooldown window, replied, opted out: drop. The defaults are the main file's (any reply excludes; 100 days after an unanswered send).

## Company normalization (before any copy)

Apply Clean, Fix B of the main file, plus these pipeline-specific points:

- Strip rebrand notes ("X is now Y", "(formerly ...)", "(acquired by ...)"), taglines after "|" or " - ", emoji and trailing punctuation.
- No dots in a company name: a dot can render as a link and hurts deliverability. "Name.ai" becomes "Name AI"; ".com", ".io", ".co" and ".dev" endings are dropped; where stripping leaves nonsense, the dot becomes a space.
- A result that looks like a person ("Dan W.") becomes blank and falls to gate 1.

## Copy checks

- Banned phrases (defaults: "free trial", "14-day", "free audit", "free 30-minute", and links or prices in a first email). Spam filters read "free" plus a number as promotional.
- Unfilled or blank variables, and literal placeholders (`{{`, "your team").
- Competitor names in copy only when the person's own signal justifies it (they viewed a comparison or migration page, or use that product). Otherwise no vendor names.
- The company in the copy equals the normalized company on the lead.

## Writing fixes

- Match patch rows on the tool's lead id or the LinkedIn URL, never on email when email can be blank. Two leads with blank emails collide, and one person's copy lands on another.
- Some LinkedIn tools share one company record across many leads; renaming it renames all of them. Fix per lead.
- Variable patches in some tools go as URL query parameters: encode spaces as `%20`, not `+`.

## Files

`_Guardrails.md`, `gates.js`, `gates.py`, `gates_test.csv`, `Hold (<date>).csv`, `Drop Log.csv`, `Audit (<date>).csv`, `_Audit Exceptions (<date>).csv`, `_Incidents.md`, and the workflow backups.
