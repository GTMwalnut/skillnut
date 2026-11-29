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

## 2. Relevance of the new role

| Fit | When |
|---|---|
| Strong | Target-function title at a company in the target industry |
| Possible | Consultant or founder; a different function in the target industry; an adjacent function (for example IT or systems for the target function, or regulatory) |
| Not relevant | Retired, left the industry, or a sales or admin role elsewhere |

## 3. New company status in the CRM (read-only)

Find the company by domain, then by name and its common variants. Check every duplicate and regional record and roll up all their deals. Then classify, taking the first that matches:

1. Existing Customer
2. Open Deal
3. Lost Deal Before
4. Opportunity (company record, no deals)
5. Lead
6. Not in CRM

Keep the deal history for the file: the outcome and latest close date.

## 4. Sub-agent batching (more than about 20 people)

Split people into batches of about 25. Give each batch to a sub-agent with the inputs it needs (name, old company, old domain, old email, LinkedIn URL if known) and the rules in `job-change-checks.md`. Each sub-agent writes one compact JSON line per person to its own file and returns only a count. Suggested fields:

`id, name, old_company, old_title, old_email, old_email_status, linkedin_url, linkedin_source, current_company, current_title, current_domain, start_date, employer_source, second_opinion_company, second_opinion_updated, moved, new_email, new_email_source, new_email_status, confidence, notes`

Merge the files with a script, check that every person in the Target List appears exactly once, and rerun any batch with missing rows.

## 5. Deliverables

### Full workbook

| Tab | Holds |
|---|---|
| Summary | The reconciled funnel, defaults used, credits spent per tool, date run |
| Movers | Everyone with Moved = Yes, all fields and sources |
| All People | Every person checked, with the Moved value and sources |
| Needs Check | Conflicts, not found, and recent leavers whose old email is invalid |

### Campaign file

Movers only, rated Strong or Possible. Columns, in this order:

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
13. Confidence
14. CRM link

**Sorting and format.** Sort by Fit (Strong first), then CRM status (in the order of section 3), then new company name. Freeze the header row and turn on filters. Color-code the CRM status, and highlight missing emails.

### Optional internal summary

Two plain sentences for an internal channel: no jargon, few numbers. Don't post it unless asked.
