# Champion sources and the people filter (Steps 1 and 2)

All of this is free and read-only.

## 1. Which deals count

Default champion sources, confirmed with the user in Stage 2:

| Segment | Counts? | Why |
|---|---|---|
| Closed won | Yes | They bought |
| Renewal won | Yes | They kept buying |
| Churned (renewal lost) | Yes | They used it, often for years |
| Partner closed won | Yes | They bought through a partner |
| Closed lost, reached demo or solution presentation or later | Yes | They evaluated seriously |
| Closed lost, 2 or more meetings logged | Yes | They evaluated seriously |
| Closed lost, earlier than that | No | One email is not a champion |
| Closed as "no opportunity" or "duplicate" | No | Not a real evaluation |

Time window: all history by default, or the last N years if the user says so.

Stage IDs are portal-specific. Map each segment to the real pipeline and stage IDs read in pre-flight; never assume them.

## 2. Pulling the deals

- Pull deals by pipeline and stage for each segment. If an API key for the CRM is available, use the bulk search API (100 per page, follow paging until the total matches); it is much faster than one MCP call per record. On HubSpot MCP, check "Showing X of Y" on every query and raise the limit until X = Y.
- For closed-lost deals, also read the stage "date entered" properties (did it ever enter demo or solution presentation, or a later stage?) and the associated meetings (count them). Apply the evaluation rule from section 1.
- Keep, for each deal: deal name, segment (outcome), close date, lost reason, competitor, deal ID (for links).
- Narrate the count per segment and how many closed-lost deals the rule removed.

**Where the same facts live in each CRM** (read-only calls only):

| Fact | HubSpot | Pipedrive |
|---|---|---|
| Outcome | Pipeline stage (closed won, closed lost, renewal stages) | Deal `status` (won, lost, open), plus `lost_reason`; renewals and churn are often a separate pipeline, a label or a custom field, so ask |
| Furthest stage reached | Stage "date entered" properties | The deal's change history (the deal flow endpoint, stage changes), compared with the pipeline's stage order |
| Meetings | Associated meetings | Activities linked to the deal, of type meeting or call, marked done |
| People on the deal | Deal-to-contact associations | The deal's main person plus its participants |
| Company | Deal-to-company association | The deal's organization |
| Customers with no deal | Lifecycle stage "customer" | Often a label or custom field on the organization; ask |

Pipedrive's API pages with `start` and `limit` (up to 500); follow `more_items_in_collection` until it is false. Use the user's API key from the file or variable they name, never printed.

## 3. The people and the function filter

**Associations.** Read deal-to-contact and deal-to-company associations in batches. Include every contact associated with a deal, CC'd contacts too. Don't score or rank the people.

**Title filter.** Build a case-insensitive keyword regex from the user's list, plus the obvious variants:
- abbreviations and spacing (for example "RevOps", "Rev Ops", "revenue operations");
- short forms people write in titles (for example "sales ops", "mktg ops");
- seniority forms (head of, director, VP, manager, lead, specialist, analyst).

**Review group (don't drop these).**
- Titles that mix target words with IT or systems words (for example "IT - Sales Operations Systems").
- Contacts with no title, only if their company has another matched contact. Otherwise exclude them.

**Broad keywords.** Generic words (for example "contract", "operations", "grants") only count at companies in the target industry. This stops a university contracts administrator or an engineering firm's operations clerk slipping in.

**Straight to Excluded.**
- Shared mailboxes and non-people: "None None", procurement@, quotes@, info@ and similar.
- Titles in the user's exclusion list (for example IT, finance, HR, procurement), unless they are in the Review group above.

**Reseller and partner deals.** Contacts linked to reseller or partner deals can point to many unrelated companies. Judge each person by their own title and company, never by the deal name.

**Spot-check.** Before finalizing, read through the excluded titles for near-misses (a misspelling, a local-language title, an abbreviation the regex missed). Say what you found and add it to the regex.

## 4. Checkpoint 1: the people workbook

An Excel file with three tabs:

| Tab | Holds |
|---|---|
| Target List | Matched people and the Review group (marked), one row each: name, email, title, company, company domain, LinkedIn URL if known, deals (segment and close date), CRM link. Step 3 and 4 columns present but blank |
| Excluded | Everyone else, with the reason (excluded function, no title, shared mailbox, not a person) |
| Summary | Deals per segment, people found, matched, Review, excluded by reason, the filter used, any changed defaults, and the credit estimate for Steps 3 and 4 |

Stop here. The user reviews it before any credits are spent.
