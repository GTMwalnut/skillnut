# Reply-stop sweep, duplicate audit and opt-out sync (Part 7.11)

Load this when the owner wants any of these, with or without the n8n workflows built:

- "Who replied on one channel and is still live on the other?" (a one-off sweep, run by Claude through the tools' APIs)
- "Who is running in two campaigns, or under two senders?" (the one-live-campaign-per-contact audit)
- "Make every unsubscribe hold in every tool" (opt-out sync)
- the same cross-channel stop on tools other than Email Bison and HeyReach (Instantly, Lemlist)

It adds to Playbook 2 (Part 7) and the account controls (Part 9). The working rules in Part 11.9 apply in full: a dry-run list first, an explicit yes for every write, a read-back after every write, keys only by name.

## Rules

- **Stop, never delete.** Stopping future emails, pausing a LinkedIn lead and unsubscribing are the only writes. Never delete a lead or remove it from a campaign: in several LinkedIn tools removal also deletes the lead's activity history, and the reason it was paused is lost with it.
- **Any reply counts, whatever its tone.** A positive, a question, a "not now" and an angry no all stop the automated touches on the other channel. Out-of-office, auto-replies, bounces and quarantine notices do not count (same filter as Part 6.6).
- **A name match alone is not the same person.** Confirm with the company or the email domain before stopping anyone on a name.
- **Read the live state again right before writing.** People get edited in the UI between calls.
- **Keep scripts in the owner's project folder,** never only in a temporary folder that gets wiped.

## Recon additions (read-only)

1. **Campaigns in scope:** running ones, plus paused and draft campaigns that may launch later. A duplicate hiding in a draft becomes live the day it launches.
2. **Identity fields:** note which fields each tool carries. The usual gap: a LinkedIn tool's inbox has no email address, and an email tool has no LinkedIn URL. Say which bridge will be used (see "Identity match").
3. **Pause state:** check how each tool exposes "paused" (see "Pause truth").

## Decisions to save (`_Rules - Reply Stop.md`)

Ask in small batches on the first run; load the file on later runs and ask only about gaps.

| Decision | Default |
|---|---|
| Which replies count | Every human reply |
| Does a LinkedIn connection accept count? | No, only a message |
| Look-back window for the sweep | Since the campaigns launched |
| Email reply | Pause on LinkedIn in every campaign |
| LinkedIn reply | Stop future emails in every email campaign where the lead is still in sequence |
| Opt-out ("remove me", "unsubscribe", "stop") | Unsubscribe in the email tool, pause on LinkedIn, add to the do-not-contact list |
| Block the whole company domain on an opt-out? | Only when the person asks for their company to be removed |
| Bounced, or no longer at the company | Stop everywhere, no reply needed |

## Job A - One-off sweep

1. Pull every human reply from each tool in the window and strip automated noise.
2. Resolve each replier to a person key (see "Identity match").
3. Look the person up in every campaign on the other channel. Keep only those still live there.
4. Show the list: name, company, the channel they replied on, the first line of the reply, where they will be stopped. Hold name-only matches for the owner's call.
5. On the owner's go, write, then read every write back.

This is the same catch-up as Part 7.8 step 6 and the daily sweep in 7.10, run on demand and for any tool pair.

## Job B - Duplicate audit (one live campaign per contact)

Pull every lead from every in-scope campaign, build person keys, group, and keep the groups with two or more **live** copies. "Live" means: in a running campaign, not paused, and not already replied, interested or finished.

**Which copy to keep:**

1. The one furthest along: messaged or replied, then accepted, then invited, then only imported.
2. If both are untouched: the one whose campaign matches the person's title or the routing rule (title to persona to sender).
3. If still tied: the older one.

Pause the rest. Before keeping a copy, re-apply the standing filters (region, title, competitor, do-not-contact), so a duplicate check never revives someone who was paused for a reason.

Show each person, the copy kept and why, and the copy paused. Flag any draft campaign that would create duplicates the day it launches. Run this audit before launching any draft campaign: that is where most duplicates hide.

## Job C - Opt-out sync

Collect unsubscribes and opt-out replies from every tool, plus the do-not-contact list. Find anyone on that union who is still live anywhere. On the owner's go: unsubscribe in the email tool, pause on LinkedIn, add to the do-not-contact list. A reply that reads like an opt-out but was classed as neutral goes to the owner.

When several jobs run together, write in this order: opt-outs first, then reply stops, then duplicate pauses.

## Log and report

Append each stop to `_Stop Log.csv` (date, person key, tool, campaign, action, reason, trigger reply id). Model report (illustrative numbers):

> 400 human replies since launch. 55 of those people were still live on the other channel: 40 replied on LinkedIn and were still in an email sequence, 15 replied by email and were still queued on LinkedIn. All 55 stopped and read back. Separately, 110 people sit in two or more campaigns, but only 4 were live in two running ones; those 4 extra copies are paused. 6 opt-outs are now unsubscribed and on your do-not-contact list. Nothing was deleted.

## Running it unattended

Run Jobs A and C only, with the saved rules. Act only on exact identity matches (email or LinkedIn slug). Hold three things in `_Exceptions (<date>).csv` and post a short summary: name-only matches, possible opt-outs that were not explicit, and anything touching more than 25 people at once. Never run Job B unattended: choosing which copy to keep needs a person.

## Identity match

- **Person key,** in priority order: lowercased email; normalized LinkedIn slug (lowercase; strip the scheme, `www.`, `linkedin.com/in/`, the trailing slash and the query string; URL-decode); first and last name plus company or email domain.
- LinkedIn tools sometimes store an internal member id instead of the vanity slug. Keep both when available and match on either.
- **Bridge LinkedIn to email:** a LinkedIn inbox thread carries the profile URL or member id, not the email. Find the email through the LinkedIn tool's campaign lead records (which carry the email that was uploaded), then through the owner's upload files.
- **Never match a patch or a stop on email when the email can be blank.** Two leads with blank emails collide, and one person's action lands on another. Use the tool's lead id or the LinkedIn URL.

## Pause truth

- Some exports leave the pause flag blank for everyone (Lemlist's lead export does). Where the export has no reliable pause flag, read the activity feed per campaign and take each lead's latest paused or resumed event. Latest "paused" means paused.
- Before moving or re-creating any LinkedIn lead between campaigns, read this pause truth first and carry the paused state across. A move that skips it silently re-activates people who were paused for a reason.

## Other tools (shape only; check the tool's documentation before first use, and treat every call as unverified until read back)

| Tool | The stop | Notes |
|---|---|---|
| Email Bison | Stop future emails for lead ids in a campaign; unsubscribe a lead; blacklist a domain or email | As built in Part 7. Only for leads still in sequence |
| Instantly | Pause the lead's sending in the campaign; add to the blocklist | Has reply webhooks for the real-time path |
| HeyReach | Stop the lead in the campaign (campaign id plus member id or profile URL) | As built in Part 7. Only for leads in sequence or pending |
| Lemlist | Pause the lead in a campaign (lead id plus campaign id); unsubscribe for opt-outs | Never remove: removal deletes the activity history |

For a real-time build on Instantly or Lemlist, follow Part 7 unchanged with that tool's reply webhook as the trigger. Where a tool has no webhook, use a schedule trigger that polls replies every 15 minutes and keeps a high-water mark. Skip any event id already in the stop log, so a repeated event does nothing.

## Files

`_Rules - Reply Stop.md`, `_Stop Log.csv`, `Duplicates (<date>).csv`, `Opt-outs (<date>).csv`, `_Exceptions (<date>).csv`, and the scripts, all in the owner's project folder.
