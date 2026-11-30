# The new job and the deliverables (Steps 4 and 5)

## 1. New work email (credits)

For every mover, use one source at a time and stop at the first valid email:

1. Clay Enrich Person and Find Contact Details, on the LinkedIn URL.
2. Clay Work Email waterfall, with name, new company and new domain.
3. Prospeo enrich-person, with name, new company and LinkedIn URL.
4. ZoomInfo enrich, only for people whose search result shows `hasEmail`.

Reject an email when:
- it is on the old company's domain, unless the CRM email was already updated to the new company;
- the provider's company doesn't match the new company (Prospeo's data is often a few years old).

Verify every new email with the email verification workflow. Record the source and the status (valid, catch-all, invalid, not found).

A finder's own "verified" flag doesn't count as verification. Re-check every email you will call valid with an independent verifier, and record which one checked it. In one run, re-checking 61 finder-verified emails found a bounce the finder had missed. Label catch-all domains separately from real bounces.

## 2. Relevance of the new role

Rate the role only after section 3, because the CRM status can override the rating.

| Fit | When |
|---|---|
| Customer: do not contact | The new company (or its parent) is an existing customer, or the mover is already a contact on a deal there. This overrides every other rating. |
| Strong | Target-function title at a company in the target industry |
| Possible | Consultant or founder; a different function in the target industry; an adjacent function (for example IT or systems for the target function, or regulatory) |
| Not relevant | Retired, left the industry, or a sales or admin role elsewhere |

The rating is a note, not a filter. Show every mover with the rating in a column, and ask the user before removing anyone. If the user asks how many people moved, give the full count, not just the Strong and Possible ones.

When the new company is not a buyer, add a one-line angle in the notes. For example: a partner or referral angle when the company sells to your market, a channel angle when it finances or services your buyers, or the specific service that fits when only one of your products applies.

## 3. New company status in the CRM (read-only)

Find the company by domain, then by name and its common variants, then by its parent company. Check every duplicate and regional record and roll up all their deals. A won deal can sit under a second company record created later, while the older record has none.

Then classify **from the deals**, taking the first that matches:

1. Existing Customer (a won deal, or an active contract)
2. Open Deal
3. Lost Deal Before
4. Opportunity (company record, no deals)
5. Lead
6. Not in CRM

**Don't trust the CRM's own status label.** Fields like "Customer" or "Prospect" drift. In one run, 6 of 7 company labels disagreed with their deals: companies that had never won a deal were labelled Customer, and paying customers were labelled Prospect. Show the label next to the deal-based status when they differ, and list the mismatches as a CRM clean-up item. Don't fix them yourself: this skill is read-only.

**The customer rule.** If the new company is an Existing Customer, the mover is Customer: do not contact. This also applies if the mover already has a second CRM record at the new company, or was on a deal there. They stay on the Movers tab but are left out of the campaign file, and the account owner decides what happens next. If the new company is only the parent or a sister company of a customer, flag it and ask the user.

Keep the deal history for the file: the outcome and latest close date.

## 4. Does the new company fit the ICP? (free to cheap)

- Check fit with a primary source where one exists (for example a public registry for regulated industries), not only an enrichment provider's industry tag.
- Every number you report about the new company (size, fleet, headcount) carries its source and the date of the record.
- A local copy of a public dataset is fine for screening, but check the numbers against the live record before handing them over. Snapshots go stale, and similar fields get mixed up: in one run, a count of light vehicles was reported as heavy trucks.
- A parent company's total is not the subsidiary's. Say which entity each number belongs to.
- If a public site blocks automated fetching, say so. Use an allowed fetch tool, after saying it costs credits, or report the number as unverified. Never guess.

## 5. Past interactions (the outreach hook)

For every mover, read what the CRM holds at the old company:

- The deals they were on, with the outcome and dates.
- The notes and meeting or call subjects linked to them or to those deals.
- Their email count and the last reply date.

Summarize this in one line: what you worked on together, how it ended, and when you last heard from them. Rank the hooks: a buyer or champion on a won deal is strongest, and a cold call with no reply is weakest. Also record the **previous company's** deal-based status (customer, open, lost), because the user will ask.

Email bodies often sit in private mailboxes the CRM API can't read. Say so, and name the deal owner who can pull the thread. Never use internal notes about why someone left (for example a termination) in outreach. Never quote internal pricing, savings figures or guarantees.

## 6. Sub-agent batching (more than about 20 people)

Split people into batches of about 25. Give each batch to a sub-agent with the inputs it needs (name, old company, old domain, old email, LinkedIn URL if known) and the rules in `job-change-checks.md`. Each sub-agent writes one compact JSON line per person to its own file and returns only a count. Suggested fields:

`id, name, old_company, old_title, old_email, old_email_status, linkedin_url, linkedin_source, current_company, current_title, current_domain, start_date, employer_source, second_opinion_company, second_opinion_updated, moved, new_email, new_email_source, new_email_status, confidence, notes`

Merge the files with a script, check that every person in the Target List appears exactly once, and rerun any batch with missing rows.

## 7. Deliverables

### Full workbook

| Tab | Holds |
|---|---|
| Summary | The reconciled funnel, defaults used, credits spent per tool, date run |
| Movers | Everyone with Moved = Yes, all fields and sources, including Customer: do not contact rows (flagged) |
| All People | Every person checked, with the Moved value and sources |
| Needs Check | Conflicts, not found, and recent leavers whose old email is invalid |

### Campaign file

Every mover except Customer: do not contact, with Fit as a column. Offer to drop the Not relevant rows; never drop them silently. Columns, in this order:

1. Name
2. Fit
3. LinkedIn URL
4. Email
5. Email Status
6. Previous Company
7. Previous Job Title
8. New Company
9. New Job Title
10. New Company Status in CRM
11. Deals at New Company
12. Deal History (outcome and latest close)
13. Previous Company Status in CRM (from deals)
14. Past Interaction (the hook, one line)
15. Fleet or size of the new company, with its source and date (when it matters to the ICP)
16. Confidence
17. CRM link

**Sorting and format.** Sort by Fit (Strong first), then CRM status (in the order of section 3), then new company name. Freeze the header row and turn on filters. Color-code the CRM status, and highlight missing emails.

### Optional internal summary

Two plain sentences for an internal channel: no jargon, few numbers. Don't post it unless asked.
