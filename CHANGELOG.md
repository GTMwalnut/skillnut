# Changelog

## 0.2.14

- attio-implementation-playbook: new section 3.9, loading a researched prospect list by API (workspace check, signals with evidence, duplicate checks, dry run, load five first, undo log, views). Connector tool map corrected: it can now create objects, attributes and views. Three API rows and two troubleshooting rows added.

## 0.2.13

- campaign-instructions-agent: new skill. Starts from the reason for a campaign (nine triggers, from cold outreach to retargeting), writes a one-page brief, then runs the list, check, copy and upload skills in the right order. Ends with campaigns in draft and a README.
- client-onboarding-agent: new skill. Takes a new client from signed contract to ready-to-launch: tools sheet, onboarding email, kickoff agenda, inbox and LinkedIn setup, access list, tracker, and a 25-question ICP questionnaire as a Word file or Google Doc.
- skillnut-start: catalogue rows, menu entries and two common paths for both.

## 0.2.12

- cold-email-inbox-setup: new skill. Takes newly bought outreach domains to inboxes ready to send cold email: checks each domain, plans the inboxes, writes a step-by-step setup guide for the domain owner (Google Workspace first, Microsoft 365 covered) and verifies SPF, DKIM, DMARC and forwarding before warm-up.
- skillnut-start: catalogue row and menu entry for cold-email-inbox-setup.

## 0.2.11

- ai-seo-blog-engine: new skill. Sets up and runs an AI SEO blog that plans keywords, writes posts from your own material, checks each one against 19 rules, humanizes it and publishes only what you approve. Webflow by default, with notes for other sites.
- skillnut-start: catalogue row and menu entry for ai-seo-blog-engine.

## 0.2.10

- buying-signals-playbook and gtm-automations: social and keyword listening now uses Apify (or Clay), replacing a listening tool that has shut down.

## 0.2.9

- long-video-to-youtube-shorts: a new script cleans titles, descriptions and tags before upload. It removes hidden watermark characters and stops the upload if any text is addressed to AI agents.

## 0.2.8

- email-and-linkedin-sequencer-lead-upload: corrected the HeyReach path for updating a lead's custom fields (the short path returns 404), added the list variant, how updates and deletes behave, and where to find HeyReach's full endpoint list.

## 0.2.7

- New skill: voiceover-promo-shorts. Makes animated, voiced promo Shorts from a link (repo, product page or docs), with no camera or footage.
- The separate edition for Claude's plugin directory is no longer built.

## 0.2.6

- The listing now has a "People in your data" section: the plugin does not record or track anyone, it reads data from your own tools, and the people in that data are told (recording notice, cookie consent, opt-out on every message).
- Seven skills now confirm this before they use recordings, visitor data or intent signals: sales-call-insights, meeting-to-training-doc, icp-builder, gtm-automations, lead-attribution-analysis, buying-signals-playbook, reo-to-email-bison-and-heyreach.

## 0.2.5

- New skill: client-case-study-builder. Turns client work into a publishable case study, with a fact-check table and a client-leak check.
- New skill: construction-project-outreach. Turns construction project-bid exports into email and LinkedIn outreach to owners, architects and general contractors.
- New skill: outbound-meetings-forecast. Forecasts meetings against a commitment from live email and LinkedIn numbers, with the gap and how to close it.
- campaign-send-checklist: a Pipeline mode for automated flows (always-on gates, a live-campaign audit, an incident playbook), plus two company-name fixes.
- n8n-gtme-playbooks: a one-off reply-stop sweep, a duplicate-campaign audit, opt-out sync, and notes for Instantly and Lemlist.
- email-and-linkedin-sequencer-lead-upload: moving live LinkedIn campaigns to a new tool or a new sender.
- skillnut-start: the guide lists the three new skills.

## 0.2.4

- champion-change-campaign: lessons from a live run.
  - The new company's CRM status now comes from its deals, not the status label.
  - People who moved to an existing customer are marked "do not contact" and kept off the campaign file.
  - The fit rating is a note, never a filter.
  - Every email is re-checked with an independent verifier.
  - The new company's ICP fit is checked against a primary source, with each number's source and date.
  - Past interactions are used as outreach hooks.
  - Five new lessons learned.

## 0.2.3

- email-and-linkedin-sequencer-lead-upload and email-linkedin-orchestrator: four reference files (Email Bison and HeyReach API notes, bounce recovery, tool API notes) were missing from GitHub and are now included.

## 0.2.2

- New skill: champion-change-campaign. Finds past champions from CRM deals who have moved to a new company, with their new title and verified email, read-only.

## 0.2.1

- Plugin file lists the repository, documentation, support, privacy and terms links.
- meeting-to-training-doc: plainer download commands.

## 0.2.0

- All 41 skills are free, in one plugin.

## 0.1.0

- First release.
