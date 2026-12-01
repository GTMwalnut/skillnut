# Moving live LinkedIn outreach between tools or senders (Migrate, LinkedIn)

Read this before the first write of a Migrate run where the thing being moved is a **running LinkedIn campaign**: from one LinkedIn tool to another (for example Lemlist to HeyReach), or from one sender to another in the same tool (a rep leaves, a founder profile is retired, regions or personas are reassigned). It also covers auditing a move that already happened.

`sequencer-migration.md` covers email leads and one-time lists, and its rules still apply here (the central lead table, the suppression matrix, the run log). This file adds what is different on LinkedIn: every person sits at a step, with an invite pending or accepted, and may be paused for a reason the export does not show.

## The rules

- **Snapshot before you touch.** No lead is moved, paused or removed until every lead's full state is saved to disk. Removal in some tools deletes the lead's activity history, so the snapshot is the only record left afterwards.
- **Create first, remove last.** A lead is added to the target and read back before it is paused or removed in the source. Never the other way round.
- **Paused means paused for a reason.** A lead the user paused stays paused in the target, or is not moved. Never re-activate anyone by accident.
- **One live campaign per person.** At no point may a person be live in two running campaigns, in either tool, across any sender.
- **Every write needs the user's go,** and the pilot comes before the bulk move.
- **Keep scripts and logs in the user's project folder.** Every write is logged (lead, source, target, result) so any step can be undone.

## Step 1 - Intake

| Ask | Why it matters |
|---|---|
| The move: new tool, new sender, or an audit of an earlier move | An audit runs Steps 2, 3 and 9 only and writes nothing |
| Source and target tools, and where the keys live (labels only) | Both are read before anything moves |
| Who is leaving or losing leads, who receives them, and the routing rule (for example one persona or region to each sender) | Decides who goes where |
| Which campaigns are in scope | All running ones, or a list |
| Anything that feeds or watches these campaigns: n8n or Zapier flows, webhooks, reply alerts, dashboards | They must be re-pointed in Step 8 |
| The folder for the migration files | Snapshot, plan and logs live there |

## Step 2 - Recon (read-only)

1. **Senders.** List the LinkedIn accounts in both tools: connected or not, daily limits for invites, messages, profile visits and network checks, working hours and time zone. A sender not yet connected in the target tool blocks a tool move; say so now.
2. **Campaigns.** For each in scope: status, sender, sequence steps, and the per-lead variables each step reads (connection note, messages, InMail subject and body, any custom field).
3. **Feeders.** Every automation that adds leads to or reads from these campaigns.

Owner-decision points: a sender not connected in the target; a campaign whose steps read a variable some leads lack; one LinkedIn account connected to both tools (the limits are shared, so lower the source limits while both run).

## Step 3 - Inventory and state snapshot (read-only)

For every lead in every campaign in scope, record: person, LinkedIn URL (and member id if the tool stores one), company, title, country, campaign, sender, current step, invite sent, accepted or pending, last message sent, replied (and when), opted out, **paused (and the reason, if known)**, every variable value, and the source lead id.

Then put everyone in one bucket:

| Bucket | Meaning | Default |
|---|---|---|
| Not started | Queued, no invite yet | Move |
| Invite pending | Invite sent, not accepted | Pilot first (Step 6); otherwise let it drain in the source |
| Accepted, no message | Connected, waiting for message 1 | Move to a campaign that starts at message 1 |
| Mid-sequence | Message 1 or 2 sent | Move to a campaign that starts at the next message |
| Replied | Any reply | Never move; hand to the reply owner |
| Opted out | Asked to stop | Never move; add to do-not-contact |
| Paused | Paused by the user or a rule | Never re-activate; move as paused, or leave |
| Finished | Sequence complete, no reply | Leave |

Cross-check replied, bounced and unsubscribed in the email tool too, so a person who replied by email is not moved into a LinkedIn sequence.

Report the counts. Model (illustrative numbers):

> Snapshot saved: 4,000 people. 1,100 invite pending, 10 accepted with no message, 190 after message 1, 70 after message 2, 200 replied, 1,900 paused on purpose, 530 not started. The paused 1,900 will not be touched.

## Step 4 - Move plan

1. **Map campaigns.** Default to one target campaign per source campaign (same signal, same name, new sender or tool), so reporting by signal still works. Where people sit at different steps, split the target by start point (for example "Signal X - from message 2").
2. **Route people** by the user's rule (region, persona, sender).
3. **Re-apply standing filters** (do-not-contact, competitors, country allowlist, title rules). A move is a good moment to catch people who should never have been in.
4. **Dedupe against the target.** Anyone already live in any running campaign in the target tool, or already connected to the receiving sender, is excluded or handled by the user's rule.
5. **Fill variables.** Every lead needs every variable the target steps read. Fill blanks from the source campaign's own templates; never send a step with a blank variable. Copy the subject and signature lines too: an InMail signed with the old sender's name is a common leak.

Show the plan as a table (source campaign, target campaign, sender, move, keep in source, drop, reason) and get one approval.

## Step 5 - Build the target

Create the target campaigns or lists with the agreed sequences, limits and schedule, left in draft. Leave out steps that only waste quota (see "Limits"). Read each one back and show it. Nothing is started.

Duplicate campaigns from the **receiving** sender's own campaign, never the leaving sender's, so fixed text (InMail signatures, "I'm the founder") does not carry the old name.

## Step 6 - Pilot

Move five people per bucket per sender. Read them back in the target, confirm the variables rendered, confirm the source copy is paused or removed, and check that the target does not re-invite anyone with a pending invite. If the target tool does not detect an existing pending invite, let those people drain in the source. Go on only with the user's go.

## Step 7 - Cut over

Run the bulk move in this order: create in the target, read back, then pause or remove in the source, logging every write. Narrate in batches. Then start the target campaigns, lower or pause the source campaigns, and finish source campaigns that have nobody left.

## Step 8 - Re-point automations

Update every feeder and watcher found in Step 2: lead-push flows now write to the target; reply watchers and interested-lead alerts listen to the target; the cross-channel stop covers the new senders and campaigns; job-change flows and dashboards read the target. Back up each flow before editing, change only the nodes involved, and test with one dummy event. A webhook left pointing at the old tool keeps pushing new leads into it for weeks.

## Step 9 - Verify and hand over

Pull both tools again and reconcile: before = moved + kept in source + dropped + replied + paused. Show the table, plus four checks:

| Check | Must be |
|---|---|
| People live in more than one running campaign | Zero |
| People paused before who are now active | Zero |
| Leads with a blank variable in a step that will send | Zero |
| Accepted people with no message 1 after two working days | Zero; any count is a quota bottleneck (see "Limits") |

How to run them:

- **Double-live:** group all running-campaign leads across both tools by LinkedIn slug, member id and normalized name; any group with two live rows fails. Resolve name-only matches by company.
- **Re-activated:** the snapshot says paused, and the lead is now active in any campaign.
- **Stuck accepts:** accepted more than two working days ago, no message sent, no reply.

Suggest a second check three working days later: accepted people with no first message is the first sign of a quota problem.

## Tool notes (verify against the live tool before relying on them)

**Lemlist**

- The campaign leads export gives variables and step state, but its pause field is blank for everyone. Pause state lives in the activities feed: pull activities per campaign and take each lead's latest paused or resumed event.
- Removing a lead from a campaign deletes its activities, so snapshot first.
- Decode CSV exports as UTF-8 explicitly; a latin-1 default garbles accented names.
- Leads added by API land in review status; launch them or turn on auto-review when the campaign starts.
- Update variables with a JSON body on the campaign-lead endpoint; the variables endpoint that takes query parameters mangles spaces.
- Editing the delay of an existing conditional step can return success and change nothing; insert a wait step instead.

**HeyReach** (the full reference is `heyreach-api.md`)

- Sales Navigator URLs (`/sales/lead/...`) are silently dropped; convert to `/in/<member id>` first.
- A lead with a blank last name is silently dropped; send "-" and the tool fills the scraped name.
- The count returned by an add-to-list call is unreliable; recount the list about 20 to 30 seconds later.
- Turn on "exclude people contacted by this sender in other campaigns".

## Limits

- Typical daily caps per sender: invites 15 to 25 (ramp a new sender), profile visits about 30, network checks about 30.
- Profile-visit steps and "is in network" checks share these quotas. A saturated quota silently stops message 1 from going to people who accepted. Leave visit and endorse steps out of new sequences.
- One LinkedIn account connected to two tools shares one set of LinkedIn limits.

## Files

`<folder>/<date> migration/` with `snapshot.csv`, `move_plan.csv`, `move_log.jsonl`, `automations_changed.md` and `verification.md`.
