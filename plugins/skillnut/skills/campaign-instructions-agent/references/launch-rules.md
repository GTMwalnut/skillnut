# Launch rules

Defaults from real campaigns. If the client already has a campaign that works, copy its settings instead: read them from the tool, do not trust memory.

## Default settings

**Email**

| Setting | Default |
|---|---|
| Steps | 3 emails. Email 2 replies in the same thread, email 3 starts a new one |
| Waits | About 3 to 4 days between steps |
| Days and hours | Tuesday to Friday, or Monday to Friday, 9:00 to 17:00 in the reader's time zone |
| Per receiving company | 1 a day, 3 at most |
| Format | Plain text, open and click tracking off |
| Order | New leads first, unless follow-ups are piling up |
| Inboxes | At least 14 days old, connected, warm-up score 90 or more, signature set |
| Spam-word check | Run it on every version, including spintax options |

**LinkedIn**

| Setting | Default |
|---|---|
| Shape | Check connection first. Connected: message, then a second message. Not connected: blank request, then messages after they accept, then InMail if they do not |
| Waits | First message 1 to 2 days after accepting, second 3 to 4 days later, InMail after about 10 days |
| Withdraw | Unanswered requests after about 25 days |
| Volume | Under 15 requests a day per profile |
| InMail and long messages | Need Sales Navigator on the sender's profile. Check before building the step |
| Copy | Short paragraphs with blank lines, no spintax, two plain versions if testing |

**Both**
- Senders match territory: one seller's accounts never get another seller's name.
- Personal notes ("we met at...") go out only from the person who can truthfully say it.
- One campaign per channel. Split only when copy, sender or territory differs.
- Name: `<Audience> | <Angle> | <Owner> | <Mon YY>`, the same on both channels.

## Moving people between campaigns (retargeting, refills, relaunches)

Order matters. Get a yes on the plan, with names and counts, before step 2.

1. **Snapshot.** Export who is in the old campaigns, the step each person is on, and who replied, bounced or unsubscribed. Keep the file.
2. **Pause the old campaign** on both channels. Pause, do not delete: its history is what proves who was contacted.
3. **Sort people into groups:**

| Group | What happens |
|---|---|
| Replied, on any channel | Out of everything |
| Bounced or unsubscribed | Out of email. A gateway bounce may go to LinkedIn; an unsubscribe goes nowhere |
| Never contacted | Move to the new campaign |
| Mid-sequence | The user decides: let them finish, or stop and move them |
| Finished, no reply, past cooling off | Move, with the new angle |
| Finished, no reply, too recent | Hold, with the date they become free |

4. **Take them out of the old campaign, then add them to the new one.** Nobody is active in both.
5. **Watch the "exclude people from other campaigns" switches.** Sequencers skip known leads by default, so a retargeting upload can quietly load a fraction of the list. Turn off only the switch that blocks this move, and keep blacklists and unsubscribes on.
6. **Compare counts:** planned to move = loaded + skipped, with a reason for each skip.
7. **Resume the old campaign only if** people were meant to stay in it.

## Tool behaviour that catches people out

Check it still holds in the tool you use; these change.

- Some email tools render the queue at launch. Editing the template later does not change emails already queued: pause, edit, resume, then read a queued email.
- Some LinkedIn tools lock the steps once a campaign has started. A step change means a new campaign, so get the steps right in draft.
- LinkedIn tools may silently drop leads with a blank last name, or show raw profile names. Fill the last name and send your own first-name field.
- People already connected to a sender may only be addable after launch, tied to that sender.
- A follow-up subject that already has "Re:" can go out as "Re: Re:". Read a rendered follow-up.
- A number in the copy (fleet size, headcount, savings) needs one trusted source and a sensible range. Outside the range, use the version without the number.

## Pre-launch check

Report pass or fail, with the count behind it.

**People**
- [ ] Loaded = planned, on each channel
- [ ] No customer, open deal or do-not-contact company, checked against the CRM today
- [ ] Nobody who ever replied on any channel
- [ ] Nobody in two live campaigns on the same channel, no duplicates
- [ ] Email domain matches the company; recent job movers removed

**Message**
- [ ] At least 5 rendered messages read in full, per version and per step
- [ ] No empty fields, no leftover brackets, fallback text reads naturally
- [ ] Names and companies read the way a person would write them
- [ ] Every customer name and number is approved for use
- [ ] Final text in the tool matches the approved text

**Setup**
- [ ] Right senders for each campaign, all connected and healthy
- [ ] Signatures, schedule, time zone, limits and tracking are correct
- [ ] Reply stop works across channels: test it with one internal contact
- [ ] Reply alerts reach a named person
- [ ] Opt-out wording checked for the countries on the list

## README template

Save as `README - <campaign> (<date>).md` in the campaign folder.

```
# <Campaign>: status as of <date>

## 1. Why we launched it
<goal sentence and trigger>

## 2. What is live
| Campaign | Channel | ID | People | Senders | Schedule | Status |

## 3. Where the list came from
| Step | People in | Removed | Left | Why |

## 4. Copy
<where the approved text lives, what was changed and by whom. The tool is the source of truth.>

## 5. Rules in force
<exclusions, stop rules, phrases to avoid, client decisions with dates>

## 6. Not done, or waiting
<open questions, held people, who owes what>

## 7. Before you change anything
<old campaigns that were paused or replaced, tool quirks met, file and script locations>
```

Keep keys, passwords and personal data out of the README. Name the key file, never its contents.
