# ICP and messaging intake

## The ICP questionnaire (what the client fills in)

A short document of tick boxes, yes/no questions and blanks: about 25 questions, three pages, 15 minutes. **It asks; it does not answer.** Do not send a filled-in ICP for the client to correct unless the user asks for one.

The questions live in `icp-questionnaire-template.md`. To make one:

1. **Copy the template** into the client's folder. Never edit the master.
2. **Put the product or company name in the title.** One questionnaire per product when the buyers differ.
3. **Fit the choices to this client.** Use the website, the contract and the tools you can already read:
   - Swap in the regions, industries, reasons to buy, job title examples and signals that make sense for them.
   - Under "Tools and setup", name real tools. For a software client: "Which platforms should they run?" with tick boxes. If tools do not matter, remove the section.
   - Add one or two questions only this client needs, and remove the ones the contract already settles.
   - If one of their tools is already set to something, add it as a short hint: "(Your signal tool is set to 251+)". Check it first.
   - Never tick a box for them.
4. **Keep these every time:** employee size, revenue, company keywords, buying committee, job title keywords, seniority from Manager to CXO, who to leave out, three best customers and one poor fit. Keep "Not needed" on size, revenue and keywords, so nobody gets stuck.
5. **Keep it easy:** plain questions, one idea each, plenty of space, no more than 28 questions.
6. **Show the user the questions** before building the file.

**Build it**

```
python scripts/build_icp_questionnaire.py <client questions>.md "<Client> - ICP Questionnaire.docx"
```

This makes a Word file with boxes the client can click. It needs Python with `python-docx`. It stops if a [placeholder] is left, and never overwrites a file, since that file may hold answers. For a blank master copy, use the template as it is and add `--blank`. If Python is not available, build the same layout with whatever document tool there is.

**As an online document** (Google Docs)

1. Build it again with `--google` and a new file name. The choices go into a three-column table.
2. Upload it to the right account's Drive, converted to a Google Doc.
3. Turn each choice into a real tick box: for every table cell with text, apply the `BULLET_CHECKBOX` bullet preset through the Docs API. Set the table borders to zero width.
4. Read it back: same number of questions, a tick box on every choice, no question split over two pages.
5. Leave it private. When the user says send, share it with named people as **Editor**; with less access they cannot fill it in.

**When it comes back:** list the answers, the blanks and anything that clashes with the contract or another tool. Ask about those only, then write the ICP and get the sign-off at the end of this file.

## The working list

The sections below are for the operator, not for the client. Use them in the kickoff, and to spot what the questionnaire did not cover (territories, senders, messaging, how we work together).

If the client has no clear answer, do not push for a document. Run a 45-minute working session, or use icp-builder on their won deals and call recordings.

## 1. Companies to target

| Question | Notes |
|---|---|
| Segments, in order of priority | Two or three at most to start. Which one closes fastest today? |
| Industries, and sub-industries that do **not** fit | "Manufacturing" is too wide. Which kinds? |
| Employee range | |
| Revenue range | |
| The number that really decides fit | It may not be revenue. Fleet size, locations, developers, patients, loan volume |
| Geography | Countries, states, time zones. Any place legally off limits? |
| Keywords and technology | Words on their site, tools they use, tools that rule them out |
| Must-have accounts | A named list, if there is one |
| Three best customers, and why they bought | The most useful answer on this page |
| Three bad-fit customers, and why | The second most useful |

## 2. People to target

| Question | Notes |
|---|---|
| Titles, by segment | Who signs, who feels the problem, who uses it |
| Lowest seniority worth contacting | |
| Titles to exclude | For example assistants, interns, sales, HR, consultants |
| Different titles by company size? | An owner at 20 people is a department head at 2,000 |
| How many people per company | Start with 3 to 5 |

## 3. Who we must never contact

This is the section that prevents damage. Ask for it early and check it before every campaign.

| List | Ask for |
|---|---|
| Current customers | All of them, with website domains, plus parent and sister companies |
| Open deals and pipeline | From the CRM, live, not an export from last month |
| Churned customers | In or out? If in, with a different message |
| Accounts sellers are working by hand | Often not in the CRM. Ask the sellers |
| Partners, suppliers, investors | |
| Competitors | |
| People who asked not to be contacted | From every earlier tool |
| Friends and close contacts of the founders | These cause the most awkward calls |
| Government or regulated bodies | If the client does not want them contacted |

Ask for domains as well as names. The same company is often in a CRM twice under two spellings.

## 4. Territories and senders

| Question | Notes |
|---|---|
| Who owns which region, segment or account | A table, not a description |
| What happens when an account sits in two territories | One rule, written down |
| Which person sends to which group | Sender, account owner and meeting owner should match |
| Whose calendar gets the meeting | With the booking link |

## 5. Messaging

| Question | Notes |
|---|---|
| What the product does, in one sentence a neighbour would understand | |
| The problem in the buyer's own words | Better from call recordings than from a deck |
| Value for each segment and each title | Only where it really differs |
| Proof: customers, results, numbers | With a source for every number |
| Customer names we may use, and names we may not | Get this in writing |
| Common objections and the honest answer | |
| Competitors, and how you win | |
| Words you use, words you never use | |
| What we can offer | A call, an audit, a sample, a document |
| Things we must not promise | Prices, dates, compliance claims |

**Material to share:** sales call recordings or transcripts (10 is plenty), the sales deck, case studies, a product walkthrough, the messaging document, and past campaigns with their results, even the bad ones. sales-call-insights turns the recordings into usable language.

## 6. How we work together

| Question | Notes |
|---|---|
| What is a qualified meeting | Title, company size, need, attended. Agree before the first one is booked |
| Who approves lists, copy and launches | One name each, with a backup |
| How fast approvals come back | Two working days is a fair default |
| Who answers replies, and how fast | Same day is best for a positive reply |
| What must happen in the CRM | Which object, which owner, which stage |

## The sign-off

Turn the answers into one page: segments, companies in and out, titles in and out, exclusions, territories, senders. Send it with:

> Here is the targeting as we understood it. Please correct anything that is wrong. Once you reply "approved", we build the first list from it, and you will see that list before anyone is contacted.

Save the approval with its date. When the ICP changes later, change this page first, then the lists.
