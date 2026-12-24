# Access, API keys, tracker and timeline

## 1. The operator's identity at the client

Best: an email ID on the client's domain. Second best: the operator's own work address.

When the client creates one:
- Ask for the mailbox and the sign-in (Google or Microsoft), since many tools log in through it.
- Expect a password reset and two-factor setup at first login. Set up the authenticator the same day.
- Use it only for this client.
- Keep a list of every tool it was invited to. That list is the switch-off list later.

## 2. Access to ask for

| System | Level | Why, in the client's words |
|---|---|---|
| CRM (HubSpot, Pipedrive, Attio, Salesforce, Notion) | Read on companies, contacts, deals, activities. Write later, only if agreed | So customers and open deals are never cold emailed |
| Inbox provider | Team member who can place orders | So we can set up domains without taking your time |
| LinkedIn tool | Manager | To build campaigns; each sender keeps their own login |
| Email sending tool | Admin of the client's workspace | To run campaigns |
| Signal or intent tool | Member, plus an API key from an admin | To see who is showing interest |
| Automation (n8n, Zapier) | Editor | To send reply alerts and sync the CRM |
| Call recordings | Read on selected calls | To write in your buyers' words |
| Website and analytics | Usually none | Only if a tracking script is part of the scope; ask their developer to add it |

Test every access the day it arrives: log in, open one known record, confirm the data shows. An account that logs in but shows no data is a permission problem, and it is common.

## 3. API keys

**Ask well.** Name the key, its purpose, the smallest permission that works, and who can create it. Many tools only let admins do it.

**Receive safely.** Password manager or one-time secret link. Never email, chat or a spreadsheet.

**Store separately.** One private environment file per client, outside any shared or synced project folder and never in version control:

```
# clients/<client>/.env      (private, never committed)
CLIENT_CRM_TOKEN=
CLIENT_LINKEDIN_TOOL_KEY=
CLIENT_EMAIL_TOOL_KEY=
CLIENT_SIGNAL_TOOL_KEY=
CLIENT_AUTOMATION_KEY=
```

Create the file with empty names and let the user paste the values in. Never ask for a key in the chat, and never display one.

**Check it works** with one small read-only call, then write in the tracker: key name, tool, scope, created by, date. Never the value.

**Two clients on the same tool** means two keys in two files. Before any write, confirm the workspace name that the key opens.

## 4. The tracker

One table, sorted by date. This is the only list the client sees.

| # | Item | Owner | Due | Blocks | Status | Note |
|---|---|---|---|---|---|---|
| 1 | Card on the inbox account | Client | | Launch date | | |
| 2 | Email ID for the operator | Client | | Nothing, it helps | | |
| 3 | Approve domain names, sender names and amount | Client | | Warm-up | | |
| 4 | Buy domains and inboxes, DNS, redirects, photos | Operator | | Warm-up | | |
| 5 | Warm-up started | Operator | | Email launch | | |
| 6 | LinkedIn workspace, manager invite, senders added | Client | | LinkedIn launch | | |
| 7 | Senders connect their profiles | Senders | | LinkedIn launch | | |
| 8 | CRM access | Client | | Exclusions | | |
| 9 | ICP questionnaire returned | Client | | List | | |
| 10 | Customers, open deals, do-not-contact | Client | | Any send | | |
| 11 | ICP signed off | Client | | List | | |
| 12 | Calls, proof, approved customer names | Client | | Copy | | |
| 13 | First list reviewed | Client | | Launch | | |
| 14 | Copy approved | Client | | Launch | | |
| 15 | Reply handling and alerts tested | Both | | Launch | | |
| 16 | Weekly review booked | Both | | | | |

Keep an internal copy with extra columns the client does not need: key names, partner link used, referral confirmed.

## 5. The timeline

| Day | What happens |
|---|---|
| 0 | Contract signed |
| 1 to 2 | Onboarding email, tools sheet, channel invite |
| 2 to 4 | Kickoff; card added; domains and senders approved |
| 4 to 7 | Inboxes delivered, checked, warm-up starts |
| 5 to 10 | Access tested; ICP and exclusions signed off; LinkedIn connected |
| 8 to 14 | First list reviewed, copy approved, LinkedIn may start |
| 18 to 21 | Warm-up done, ready-to-launch check, email starts |

Every day the card is late moves the last line by a day. Say this at the kickoff.

## 6. When the engagement ends

Agree this at the start; it builds trust.
- Subscriptions to cancel or keep, with renewal dates
- Domains, inboxes, workspaces and automations: already in the client's name, so nothing moves
- Anything in the operator's accounts: exported and handed over
- Keys revoked, the operator's email ID closed, senders disconnected
- Do-not-contact list and past campaign data given to the client
