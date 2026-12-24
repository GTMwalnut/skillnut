# Domains, inboxes and LinkedIn: the runbook

"C" is the client, "O" is the operator.

## A. Domains and inboxes

| # | Step | Who | Note |
|---|---|---|---|
| 1 | Sign up to the inbox provider and add a card | C | Card goes in the tool, never in a message |
| 2 | Invite the operator as a team member | C | If the provider has no team seats, use a password manager |
| 3 | List domains and inboxes the client already has for outreach | C | Health-check them before reusing. Never use the main company domain |
| 4 | Propose domain names | O | See the naming rules below |
| 5 | Agree who sends | C | Real people. The same people usually send on LinkedIn, so the two channels match |
| 6 | Send names and the exact amount for approval | O | See the message below |
| 7 | Buy the domains, order the inboxes | O | Some providers also need an order form: fill it in or nothing starts |
| 8 | Redirect each new domain to the client's main website | O | Changes only the new domains. The main domain is not touched |
| 9 | Add a photo and signature to each inbox | O | With the sender's agreement (see below) |
| 10 | Check SPF, DKIM, DMARC and MX on every domain | O | Use cold-email-inbox-setup |
| 11 | Connect inboxes to the sending tool, start warm-up | O | Write down the start date |
| 12 | Tell the client the first safe sending date | O | Warm-up start plus 14 days at least |

**Domain names**
- Start from the brand: get[brand], try[brand], [brand]hq, [brand]team, [brand] plus their category.
- `.com` first. No hyphens, no numbers, no misspellings of the brand.
- Easy to read aloud, and clearly the same company.
- Offer 2 or 3 more names than needed. Some will be taken, and the client may dislike one.

**Approval message**

> Here is the order for your approval.
> - [N] domains: [amount], one time (renews yearly)
> - [M] inboxes ([M/N] per domain): [amount] a month
> - Sender names: [name], [name]
> - Domain names: [list]
>
> Can I go ahead? The card you added will be charged, and the receipts come to your email.

**Sender photos**
Ask the sender for a photo, or ask if their current LinkedIn photo may be used. A clear yes from that person is needed, not only from their manager. Use the same photo in email and on LinkedIn. Never use a stock or generated face.

**What the client will ask**

| Question | Answer |
|---|---|
| Why not our normal domain? | Cold email carries a spam risk. Separate domains keep your everyday email safe |
| What does the redirect do? | Anyone who types the new domain lands on your website. Your own site and email do not change |
| Why can't we start now? | A new inbox that sends a lot at once goes to spam. Warm-up builds trust slowly |
| Can we read the inboxes? | Yes. You own them, and replies are shared with you |

**Expect these delays**
- Inboxes take 2 to 3 days to be delivered. Google and Microsoft may arrive on different days.
- If the client's registrar is used, the provider needs nameservers changed or delegated access. Prefer changing nameservers over sharing a login.
- Two-factor codes and verification emails can land in the client's quarantine. Ask IT to look there first.
- A damaged domain can sometimes be swapped by the provider. Check the terms.

## B. LinkedIn

| # | Step | Who | Note |
|---|---|---|---|
| 1 | Create the workspace on the client's account, monthly plan, one seat per sender | C | In the week outreach starts |
| 2 | Invite the operator as a **manager** | C | A normal member invite fails if the operator's email already belongs to another workspace |
| 3 | Add senders as members | C | Each uses their own email |
| 4 | Connect the LinkedIn profile | Sender | They do it themselves: LinkedIn accounts > Connect account. Nobody should ask for their password |
| 5 | Remove profiles that will not send | O | An admin's profile often gets connected by accident. Ask first |
| 6 | Tidy the profile | Sender | Photo, headline, current job, company page, matching the website |
| 7 | Set limits and working hours | O | Under 15 requests a day. Start lower for a quiet profile |
| 8 | Check Premium or Sales Navigator | O | InMail and longer notes depend on it |
| 9 | Ask what to do with existing connections | C | Some senders do not want their own network messaged |

**Do not create a workspace for the client first.** If the operator makes one and the client makes another, the operator's address is stuck in the wrong one, and support has to delete the extra. Agree who creates it before anyone clicks.

**Message for the senders**

> Hi [name], we are setting up LinkedIn outreach for [company], and it will go out from your profile. You will get an invite from [tool].
> 1. Accept it and log in.
> 2. On the left, open **LinkedIn accounts** and click **Connect account**.
> 3. Follow the steps on screen. It takes about 3 minutes.
>
> Nothing is sent until you have seen the messages. You can disconnect whenever you like.

## C. The sending platform

- One workspace per client, even when the operator pays for the platform.
- Give the client a login so they can see campaigns and replies.
- Add the reply address or channel before the first campaign, not after the first reply.
- Open and click tracking stay off unless the client asks. Tracking needs an extra DNS record on every domain.

LinkedIn can start while email warms up. It gives the client something to see in week two.
