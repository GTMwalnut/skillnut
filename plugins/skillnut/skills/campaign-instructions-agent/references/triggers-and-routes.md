# Triggers and routes

Each reason for a campaign leads to a different list, a different angle and a different order of work. Find the route, then use it to fill the brief and the run plan. All routes go through the checks in Stage 4 (steps 3 to 6). No route skips suppression.

## Quick map

| Route | Trigger | Where the list comes from | What carries the message | Watch out for |
|---|---|---|---|---|
| A | New cold outreach | Fresh build | The problem and the proof | Too broad; no reason to write now |
| B | Buying signal | Signal source | The event itself | Stale signals; signals nobody can see from outside |
| C | A list we were given | The file | Why this group belongs together | Existing customers in it; bad emails; no permission |
| D | Low reply rates | Usually the same audience | Whatever the diagnosis says | Fixing the wrong layer |
| E | Scale a winner | More of the same segment | The copy that already works | Changing the copy and the list at once |
| F | Niche ICP | Hand-built, small | Their exact world, in their words | Burning a small market with a generic email |
| G | Finished or running dry | Same rules, new people | The current copy, if it works | Re-adding people already contacted |
| H | Client asked for a change | Depends on the complaint | The client's own wording | Doing the request without finding the cause |
| I | Retarget non-repliers | Old campaigns and the CRM | A new angle, not a reminder | People who did reply, on another channel |

---

## A. New cold outreach

- **Ask:** which segment first, and what would make us call it a success?
- **Skills:** icp-builder (if no written ICP) > tam-list-builder (whole market) or outbound-targeting (one tight list) > checks > copy > upload. For local businesses use local-business-outbound; for building projects use construction-project-outreach.
- **Angle:** with no signal, use a problem that is true for the whole segment, plus proof from a similar company.
- **Tip:** offer to find one signal inside the list. A 300-person segment with a reason beats 3,000 without one.

## B. Buying signal

- **Ask:** which event, how fresh must it be, and can we see it from outside the company? A signal you only learn on a sales call is no use here.
- **Skills:** buying-signals-playbook to choose and find signals. Then by type:

| Signal | Skill |
|---|---|
| Developer or repo activity | reo-to-email-bison-and-heyreach |
| A champion changed jobs | champion-change-campaign |
| Public sources, on a schedule | signal-to-crm-prospecting |
| Known accounts heating up | account-activity-surge |
| Conference, webinar, speakers | conference-outreach |

- **Angle:** the signal goes in line one, then what it usually causes, then the offer.
- **Tip:** set an age limit (for example new hires in the last 90 days). Re-check that the person is still in the role on the day of upload. Refresh only with people who are new since the last batch.

## C. A list we were given

- **Ask:** who made it, what do these people have in common, and do we have the right to contact them?
- **Skills:** campaign-send-checklist on all five modules. Given lists are the ones most likely to hold customers, duplicates and people who have left. Then fill gaps with email-data-provider-waterfall.
- **Angle:** the thing they share (same event, same lender type, same ranking list).
- **Tip:** match companies by domain and by name. One company often sits in the CRM under two names, and that is how a customer gets a cold email.

## D. Low reply rates

Diagnose in this order and stop at the first layer that fails. A better email cannot fix a spam folder.

| Layer | What to look at | If it fails |
|---|---|---|
| 1. Delivery | Bounces, inbox warm-up scores, blacklists, replies by mailbox provider | email-deliverability-metrics-and-dashboard; pause weak inboxes; no new list yet |
| 2. Volume | How many people have really been reached, and for how long | Too early to judge: say so and wait |
| 3. List | Titles and companies of people who did reply, against those who did not | icp-fit-filter; rebuild the segment; tighten titles |
| 4. Message | Replies by step, subject and version; what positive replies have in common | campaign-reply-insights, then copywriting-messaging |
| 5. Channel | LinkedIn against email for the same audience | Move weight to the channel that answers |

- Compare with other campaigns for the same client. Reuse what already got replies.
- People who already received the old message stay as they are. Change the message for people not yet contacted.
- Do not only shorten the copy. Ask what is missing: the money, the proof, or a plain reason to answer.

## E. Scale a winner

- **Ask:** what exactly is working: the segment, the message or the sender?
- **Skills:** outbound-meetings-forecast for the volume needed > tam-list-builder or outbound-targeting for more of the same > checks > upload.
- **Change one thing at a time.** New people with the same copy, or new copy with the same people.
- **Check capacity first.** More volume needs more domains and inboxes, warmed for weeks. Never push more through each inbox. New LinkedIn volume needs another sender profile.

## F. Niche ICP

- **Ask:** how many of these companies exist? If it is a few hundred, every bad email costs something.
- **Skills:** outbound-targeting with hand checks > copywriting-messaging (Research) for per-account openers > a pilot of 20 to 50 people.
- **Angle:** their exact work and words. Read job posts, their site and any call transcripts (sales-call-insights).
- **Tip:** lead with LinkedIn, or both channels with manual openers.

## G. Finished, or running out of leads

- **Ask:** did it work? If yes, refill. If nobody knows, look at the numbers before adding people.
- **Skills:** same source as last time, minus everyone already contacted on any channel > checks > upload.
- **Same campaign or a new one?** Refill the same campaign when copy, senders and settings stay the same. Start a new one when any of them changes, so results can be read apart.

## H. The client asked for a change

Turn the request into one of these, then follow that route:

| They say | It usually is | Go to |
|---|---|---|
| "Run it for this list" | A given list | C |
| "The message does not sound like us" | Copy | copywriting-messaging, with their own document as the source |
| "We are not getting replies" | Unknown until checked | D |
| "These companies are not relevant" | List | icp-fit-filter, then update the written ICP |
| "You emailed a customer" | An incident | Stop that company on every channel first, then campaign-send-checklist (guardrails). Find out why the check missed it |

- Write the client's reason in the brief in their words.
- If the evidence disagrees with the request, show it once, simply, and let them choose.

## I. Retarget people who never replied

- **Who qualifies:** contacted before, sequence finished, no reply on **any** channel, not bounced, not unsubscribed, past the cooling-off period (default 100 days since the last touch), still in the same job, company not a customer or in a deal.
- **Out-of-office is not a reply.** Everything else is, including "not now".
- **Skills:** pull history from every sending tool and the CRM > campaign-send-checklist (Prior outreach, Identity, because people move) > new angle from copywriting-messaging > upload in Migrate mode.
- **Angle:** new reason, new proof or a smaller ask. Never "just following up on my last email".
- **Then:** follow "Moving people between campaigns" in launch-rules.md.
- People whose email bounced because of a company mail gateway can go to LinkedIn instead (Bounce recovery in the upload skill).
