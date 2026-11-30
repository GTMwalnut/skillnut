# Has the person moved? (Step 3)

This step spends credits. Run the pilot first, then the rest on a yes. Record the source of every field.

## 1. Tools by job

Clay is the tested default, but the method only needs one tool per job. Use what is connected, show the user the mapping before the pilot, and price each paid job up front (check the provider's own pricing call where it has one).

| Job | Clay default | Without Clay |
|---|---|---|
| Find a missing LinkedIn URL | Person LinkedIn URL waterfall | A LinkedIn URL finder in Deepline or Oxygen; Prospeo or ZoomInfo search by name plus company |
| Current job from the LinkedIn URL (main source) | Enrich Person | A person-enrichment action that reads the live LinkedIn profile (Deepline, Oxygen, or a LinkedIn profile scraper) |
| Verify the old email | Findymail workflow | Any email verifier (in Deepline, Oxygen, or a standalone verifier) |
| Second opinion | ZoomInfo contact search | ZoomInfo, or a second provider |
| Re-find unresolved people | Clay people search, old domain, current or past tenure | People search by name plus old company or domain in Deepline, Oxygen, ZoomInfo or Prospeo |
| New work email | Find Contact Details, then Work Email waterfall | Prospeo enrich-person, a work-email waterfall in Deepline or Oxygen, ZoomInfo enrich |

The main source must read the person's current experience from fresh LinkedIn data. A provider whose job history lags by months or years (Prospeo is a common case) can supply emails, but never decides whether someone moved.

## 2. The order

1. **LinkedIn URL lookup** (Clay LinkedIn waterfall or equivalent), only for people with no LinkedIn URL. Inputs: full name, company name, company domain, work email.
2. **Person enrichment on the LinkedIn URL** (Clay Enrich Person or equivalent). This is the main source. Read the current or latest experience (in Clay, `current_experience` / `latest_experience`): company, title, start date, domain.
   - Email-only lookups rarely work; use the LinkedIn URL.
   - Percent-encode URLs that contain non-ASCII characters.
3. **Email verification on the old CRM email** (for example Clay's Findymail workflow). An invalid old email is a strong sign the person has left. A valid one means they may still be there, but catch-all domains verify every address.
4. **ZoomInfo contact search** (free) as a second opinion. Search by email first, then name plus company. Use it to settle the main source's unknowns, catch wrong-person matches, and flag conflicts.
5. **Second people-search pass** for anyone unresolved or mismatched. In Clay, use people search with the old company domain and `companyTenure: current_or_past`, filtered by name; elsewhere, search by name plus old company.
   - Try other spellings, and maiden or married names; the old email often shows the real spelling.
   - Accept a profile only if its history includes the old company.

## 3. Deciding "Moved"

| Value | When |
|---|---|
| Yes | The current employer is clearly a different organization |
| No (renamed or acquired) | A rename, a parent or subsidiary, or an acquisition: for example a division renamed after a rebrand, a regional trading name of the same parent, or a startup acquired by a larger company |
| No | Still at the old company |
| Left (no current role) | The profile shows they left and lists no new job |
| Unknown | Nothing confirmed, or the profile is clearly someone else (different name, no history at the old company) |
| Conflict | Sources disagree and can't be settled (section 4) |

Never guess. If no tool confirms the current job, it is Unknown.

## 4. Resolving conflicts

- The main source says moved, but ZoomInfo's record is more than about 12 months old: trust the main source.
- Both sources are recent, they disagree, and the old email still verifies: mark it **Conflict** and list it in Needs Check for manual review.
- The waterfall's profile has no history at the old company: reject it, mark Unknown, and try the second people-search pass.

## 5. Lessons learned (avoid these mistakes)

- **Stored job titles are often out of date.** Clay's Person Job Title field and most CRM titles lag. Use a fresh enrichment of the LinkedIn URL to decide a job change.
- **Prospeo's job history can lag by years.** Don't use it to decide whether someone moved; use it for emails only.
- **ZoomInfo searched by the old email can return the old record.** Treat it as a second opinion, not the deciding source.
- **The LinkedIn waterfall sometimes returns the wrong person.** Common names, and wrong industries (a hospitality job, an unrelated energy company), are red flags. Check that the old company appears in the job history.
- **A valid old email doesn't prove the person is still there.** Catch-all domains, common at large enterprises, verify every address.
- **Shared mailboxes are not people.** Rows like "None None", procurement@ or quotes@ go straight to Excluded.
- **Reseller and partner deals can point to many unrelated companies.** Don't let a deal name alone pull a contact into the target industry.
- **CRM company names have duplicates and regional records.** Always check by domain and several name variants before saying "Not in CRM".
- **Clay over direct MCP-over-HTTP can fail with 401.** A proxy credential doesn't cover MCP OAuth. Run Clay through the connected MCP tool in sub-agents instead.
- **A move to the old company's parent is not a move.** For example, a CFO who took a board seat at the holding company still counts as the same company under the rename/parent rule. If you're not sure, list the person for the user instead of counting them.
- **CRMs hold wrong LinkedIn URLs.** Stored URLs can point to a stranger with the same name. Check the profile's history before trusting a CRM URL, just as you would a waterfall result.
- **A first-name email (for example ryan@company) can belong to someone else.** Reject a finder's email when the person's name doesn't match beyond the first name.
- **Loose name matching against the CRM gives false hits.** One example is a short company name matching a longer one that contains it. Match new companies by domain, or by exact name plus the CRM's own search.
- **Say how each verdict was checked.** For every person, record whether the move came from a live LinkedIn profile pull or from a provider's history, and report that split. When the user asks "did you check their profile?", the answer should already be in the file.
