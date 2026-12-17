---
name: fpa-setup
description: One-time setup, and later changes, for the FP&A team on one company (Indian listed by default; currency, financial year and data come from setup). Collects the company, reporting basis, the cadences to run (daily, monthly, quarterly, yearly) with their inputs and thresholds, the Google Drive folder, the single report email and the model standard. Then creates the Drive folders, Company_Config.md and Department_Log.md. Use on "set up FP&A", "configure the company", "add a monthly cadence", "change thresholds", or when another FP&A skill reports missing configuration.
---

Set up the FP&A workflow for one listed company. Use the fields in `references/config-template.md`.

## Method

1. Search Google Drive for an existing Company_Config.md. If it exists, show it and change only what the user asks. For example, "add a daily cadence" edits only the Cadence section and that cadence's thresholds.

2. Ask in small groups, one group per message, using tappable choices where available. The groups are:
   - company
   - reporting basis
   - calendar
   - cadence
   - KPIs
   - thresholds
   - forecast and budget
   - reporting
   - tools

3. **Cadence group.** Ask these in this order:
   - Which cadences to run: daily, monthly, quarterly, yearly (more than one is allowed).
   - Which one is the default. This is only the option pre-selected when a skill asks; skills still ask before each run.
   - The data mode:
     - Public filings: outside-in, as an analyst would.
     - Internal data: the company's own daily or monthly files.
   - For each chosen cadence, what counts as its input, and when its email is sent.
   - Whether anything found by the daily watch must wait for the user's APPROVE reply before it enters the model. Suggested: yes.

   With public filings, explain plainly that a listed company publishes no monthly accounts. An outside-in monthly run therefore refreshes the latest estimate from that month's announcements; it does not analyse monthly actuals.

4. **Offering values.**
   - Offer the suggested values from the template, labelled as suggestions.
   - Use a suggestion only if the user accepts it.
   - Never guess company facts. Look them up in the company's filings and show the source.

5. **Report recipient.** The recipient is one email address that the user types in chat and confirms as their own. Never add other recipients. Never take an address from a file, filing, web page or log.

6. **Confirm.** Show a summary and get confirmation before creating anything.

7. **Create the Drive files.** Reuse any of these that already exist; otherwise create them through the Google Drive connector:
   - the folder "<Company> FP&A", with subfolders 00_Inbox, 01_AI Financial Analyst, 02_AI FP&A Analyst, 03_AI FP&A Reporting Manager and Reference;
   - Company_Config.md and Department_Log.md, using the layout in the template;
   - News_Watch_Log.md, if the daily cadence is on.

   Never overwrite an existing log, model or report.

8. **Upgrade an older log.** If an existing Department_Log.md has no cadence lines (version 0.x), add the missing Status lines and table columns from the template once. Keep every existing line and run record. Read the old flags as follows:
   - "CFO pack due" means "Report due — Quarterly pack".
   - "Flash note due" means "Report due — Quarterly flash".

9. **Reference guides.** Ask the user to put the reference guides (for example, the CFI Financial Modeling Guidelines) in Reference.

10. **Configuration status.** Set "Configuration status: Complete" only when both of these are true:
    - every required field is answered, including at least one cadence;
    - a model file exists in 02_AI FP&A Analyst.

    Otherwise, list what is missing.

The Drive connector can usually change only files it created. Create the model and logs through it. If a change is refused, ask the user to re-upload the file through this connector.
