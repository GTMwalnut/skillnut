# Client setup guide template (Google Workspace)

For the AI only. Fill in the brackets and build the document the domain owner follows. Keep it to these headings, numbered steps and tables. No explanations, no "why" paragraphs, no warm-up theory. About 3 pages. For Microsoft 365, keep the same shape and swap the steps and records from `dns-records-and-checks.md`.

Header: company name, title "Google inbox setup steps", a line "Prepared by [operator], [date]".

---

## Inboxes to create

| # | Inbox | Display name | Note |
|---|---|---|---|
| 1 | [admin inbox] | [name] | Admin login |
| 2 to N | [inbox] | [name] | |

## Step 1: Sign up for Google Workspace

1. Go to **workspace.google.com** and click **Get started**.
2. Business name: **[company]**.
3. Choose **"Yes, I have one I can use"** and enter `[primary domain]`.
4. Admin login: `[admin inbox]`.
5. Plan: **Business Starter**. Add payment details.
6. Verify the domain with **Sign in to [registrar]**.

## Step 2: Add the other domains

1. Go to **admin.google.com > Account > Domains > Manage domains > Add a domain**.
2. Enter `[domain 2]` and choose **Secondary domain** (not alias).
3. Verify with **Sign in to [registrar]**, then click **Activate Gmail**.
4. Repeat for `[domain 3]`.

## Step 3: Create the inboxes

1. Go to **admin.google.com > Directory > Users > Add new user**.
2. Create the [N-1] remaining inboxes from the table above. Pick the domain from the dropdown.

## Step 4: Add the avatar images and signatures

Do this in each of the [N] inboxes. Use the same photo and signature for all of a person's inboxes.

1. Sign in to the inbox in an incognito window.
2. Go to **myaccount.google.com > Personal info > Profile picture > Change > Upload from computer**. Crop and save.
3. In Gmail, go to **gear icon > See all settings > General > Signature > Create new**.
4. Add the signature (name, title, company, website). Plain text only. Click **Save changes**.

## Step 5: Add DNS records in [registrar]

Do this for **each domain**: **[registrar path to the DNS page]**.

| Type | Name | Value |
|---|---|---|
| MX | `@` | `smtp.google.com` (priority 1). Delete any other MX records. |
| TXT | `@` | `v=spf1 include:_spf.google.com ~all` |
| TXT | `google._domainkey` | DKIM value from Google (step 5a) |
| TXT | `_dmarc` | `v=DMARC1; p=none; rua=mailto:dmarc@[domain]` (edit the existing record, if there is one) |

### 5a. Get the DKIM value

1. Go to **admin.google.com > Apps > Google Workspace > Gmail > Authenticate email**.
2. Select the domain. Click **Generate new record**, key length **2048**, then **Generate**.
3. Copy the TXT value and add it in [registrar] as the `google._domainkey` record.
4. After 1 hour, click **Start authentication**.
5. Repeat for each domain. If Generate is not available yet, try again after 24 hours.

### 5b. Add the DMARC report addresses

1. Go to **admin.google.com > Directory > Users > [admin user] > User information > Alternate email addresses**.
2. Add `dmarc@[domain]` for each domain.

## Step 6: Forward the domains to [main website]

This is done in [registrar], not Google. It only redirects the website. Email is not affected.

1. In [registrar], go to **[registrar path to forwarding]** (GoDaddy: **My Products > Domains > [domain] > Forwarding > Add forwarding**).
2. Forward to `[main website]`, **Permanent (301)**, **Forward only** (not masking). Save.
3. Repeat for every domain.
4. Check: open each domain in a browser. It should land on [main website] (allow up to 1 hour).

## Step 7: Create app passwords

1. Go to **admin.google.com > Security > Authentication > 2-Step Verification**, tick **Allow users to turn on 2-Step Verification** and save.
2. In each of the [N] inboxes: **myaccount.google.com > Security**, turn on **2-Step Verification**.
3. Go to **myaccount.google.com/apppasswords**, name it **[sequencer]**, click **Create** and copy the 16-character code.

(If the sequencer will connect with OAuth instead, replace this step with: allow the sequencer under **Security > API controls > Manage third-party app access**, and skip the app passwords.)

## Step 8: Send the details to [operator]

Fill in this table and share it securely (password manager or a restricted sheet, not plain email).

| Email address | First name | Last name | App password |
|---|---|---|---|
| [inbox] | [first] | [last] | |

Closing line: "[Operator] will connect the inboxes to [sequencer], check the setup and start warm-up. Outreach starts after 2 to 3 weeks."

---

## Building the file

- Word: A4 or Letter to match the reader, Arial or the brand font, navy headings, tables with a dark header row, inbox addresses in a monospace font. Numbered steps as real Word numbering, not typed numbers.
- Render it (PDF or page images) and check every page before handing it over: no table split mid-row, no step orphaned from its heading.
- No images unless the user asks.
