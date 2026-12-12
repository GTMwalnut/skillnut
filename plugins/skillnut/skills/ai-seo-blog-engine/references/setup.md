# Setup guide (Stage 4 detail)

Everything the engine needs, in the order to set it up. Each part is done once. Check each one before moving on: a missing connection is the most common reason a scheduled run fails.

## 1. Connections

| Connection | Needed for | How to check it works |
|---|---|---|
| Website CMS (Webflow by default) | Drafts, publishing, reading the blog list | List the blog collection's items and read one back |
| Google Sheets | The tracker | Read row 1 of the Keywords tab |
| Google Docs | The review doc and the sources doc | Add and delete a test tab in the review doc |
| Gmail | The note to the owner after each run | Send one test email to the owner |
| Google Search Console | Sitemap resubmission, daily index checks, the Sunday data | List sitemaps for the property |
| Bing Webmaster Tools API key (optional) | Sending new URLs to Bing | `python scripts/bing_submit.py <a live URL>` returns HTTP 200 |
| Call recorder, such as Fireflies (optional) | Client stories | Search one known call by topic |
| Web search and web fetch | Research and fact checks | Built in |

The scheduled task needs the same connections attached to it, not only to the chat where you set it up. Search Console has no first-party connector in every client; if it goes through an integration platform, the rules must say to use that platform for Search Console only.

**[Other CMS]** WordPress: use a WordPress connector or the REST API with an application password stored as an environment variable; drafts are `status: draft`, the publish step sets `status: publish`, and staging is a staging site if the host offers one, otherwise a private preview. Framer, Ghost, Sanity and Contentful work the same way: map "create draft", "publish one item" and "publish the site" to that CMS's calls in the playbook's Publish flow, and write the field slugs in the site facts.

## 2. The tracker (one Google Sheet)

Create one sheet with four tabs.

**Keywords** (one row per post), columns in this order (the task finds them by header, so the owner can move them later):
Planned date, Day, Keyword, Your brief, Kind, Author, Our sources, Service page to link, Status, Notes (your feedback), Review tab, Live URL, Date live, Index status, Slug (Claude fills), CMS item ID (Claude fills).

- Status as a dropdown: Proposed, Create blog, In review, Revise, Publish, Live, Skipped. Color them (Proposed grey, Create blog blue, In review yellow, Live green).
- Kind as a dropdown: How to, Hire, Cost, Comparison, Best list, Tool, Review, Refresh.
- Freeze the first 3 columns.

**Lessons**: Date, Rule, Why, From, Status (accepted or proposed).

**Workflows** (optional): Workflow, What it does, Tools, Steps, Best for, Source, Image URL, Use (yes, check or no).

**AI checks**: Date, Question, Our page shown, Our URL, Other sites shown, Google position.

Add a short "How to use" tab for the owner: the three statuses they set (Create blog, Revise, Publish), "Link from: <slugs>" in a Live row's Notes to request internal links, and the run times.

Seed the Keywords tab with 10 to 20 rows before the first run (Stage 4 does this with the user): each with a keyword, a Kind, the service page it should lead to, and at least one source of ours in "Our sources". A keyword with nothing of ours to add gets no row.

## 3. The review doc and the sources doc

- **Review doc**: one Google Doc. The task adds one tab per post ("YYYY-MM-DD keyword") holding the review card and the full post, and backup tabs before it edits a live post. One doc with tabs, never one doc per post.
- **Sources doc**: one Google Doc with one tab per video or talk transcript, titled "<YouTube ID> <title>". First tab: "Read me". The task only reads it.
- **videos.md**: a markdown file listing every video the posts may embed. First line `## Videos`, then the embed code, then a table with the header `| Title | YouTube ID | Length | Page |` and one row per video (Page is the video page URL on the site, or "none yet"). Then a "Transcripts" table: `| YouTube ID | Tab ID |`. The gate only allows video IDs from the first table.

If the company has no videos, keep videos.md with an empty table: the gate then fails any embed, which is correct. First-hand material then comes from calls, workflows and case studies.

## 4. blog-config.json (read by every script)

Copy `scripts/blog-config.example.json` to `./blog/blog-config.json` and fill it in:

| Key | What goes in |
|---|---|
| company_name | The name used in list-post disclosures |
| site_url | The live site, with www if the site uses it, no trailing slash |
| staging_url | The staging or preview domain |
| post_path | The path before a post slug, for example `/post/` or `/blog/` |
| banned_terms | Words that must never appear (competitors the owner won't mention, retired product names) |
| never_name | Clients that must never be named, plus common spellings. This file stays private |
| own_price_patterns | Regexes for the company's own prices, if posts must never show them |

## 5. The rules file

Fill `references/playbook-template.md` into `./blog/rules.md` (Stage 4 does this with the user). Copy `references/humanizer.md` to `./blog/humanizer.md`. The scripts go to `./blog/scripts/`.

## 6. The scheduled task

Any scheduler that can run Claude with the connections above works. With Claude Code cloud scheduled tasks:

1. Put the `./blog` folder (rules.md, humanizer.md, videos.md, blog-config.json, scripts/) in a **private** Git repository and attach it to the task, or use any other way the scheduler offers to place files in the run's working folder. The task prompt stays short: "Read ./blog/rules.md in full, every line, before doing anything, and follow it exactly. Work fully on your own: nobody is watching this run."
2. Schedule: two runs a day, for example 07:07 and 20:07 in the owner's time zone (cron with the time zone set, such as `CRON_TZ=Asia/Kolkata 7 7,20 * * *`). Odd minutes avoid the busy top of the hour.
3. Attach the connections from part 1. Allow the Agent tool if the scheduler lists tools, so Step 7 can run its second read.
4. Secrets (Bing key, a WordPress app password) go in the environment's variables, never in the repo or the prompt.
5. Network: the run must reach the live site, the staging site and i.ytimg.com (thumbnails). Add the Bing endpoint (ssl.bing.com) if Bing is used. Other outside sites may be blocked; the gate then reports outside links as CHECK and the rules have the task open them with web fetch instead.

After any change to the rules, scripts or videos table, update the files the task reads (push to the repo) and check the next run's email.

## 7. Site template checks (once)

- The blog post template outputs Article (BlogPosting) schema and FAQPage schema from the CMS fields. Check one live post with a rich results test.
- The sitemap lists blog posts, and robots.txt does not block them.
- An llms.txt at the site root lists the main pages and posts (optional; the Sunday check keeps it current).
- Category and listing pages show real dates, not a static placeholder.
