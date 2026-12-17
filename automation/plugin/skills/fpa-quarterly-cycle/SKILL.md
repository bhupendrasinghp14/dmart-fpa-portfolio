---
name: fpa-quarterly-cycle
description: Runs the FP&A cycle end to end for the configured company at a chosen cadence (daily, monthly, quarterly or yearly). It asks which cadence and period first, unless they are already given. It then runs the Financial Analyst, FP&A Analyst and Reporting Manager in the right order for that cadence, and stops safely when data is held or approval is pending. Use on "run the daily / monthly / quarterly / yearly cycle", "run the FP&A cycle", "check for new results", or from a scheduled task.
---

Run the three roles in the right order for one cadence and one period. Each role follows its own skill instructions. This skill decides only the cadence, the order and when to stop.

## Step 0 — Cadence and period (ask before applying)

1. **Read the config.** Read Company_Config.md and Department_Log.md in the "<Company> FP&A" folder. If configuration is incomplete, stop and say what is missing.

2. **Given in the request.** If the request names a cadence (daily, monthly, quarterly or yearly), use it. If it also names a period, use that too.

3. **Ask if missing.** If the cadence or period is missing and the user is present, ask before doing anything else. Use one AskUserQuestion call, or plain text if that tool is absent, with two questions:
   - **Cadence:** offer only the cadences listed under "Cadences in use", and mark the config's default cadence "(Recommended)".
   - **Period:** suggest the default for the cadence:
     - Daily: everything published since "Last daily run".
     - Monthly: the last completed month.
     - Quarterly: the oldest unprocessed quarter in 00_Inbox.
     - Yearly: the last FY whose Q4 results are filed.

   Wait for the answer.

4. **No one present.** If no one can answer (a scheduled or unattended run), never ask and never guess the cadence.
   - Use the cadence the run's instruction names, and the default period for it.
   - If no cadence is named, change nothing except one run record, "Stopped — cadence not given". Send no email.

5. **Cadence not in use.** If the chosen cadence is not in "Cadences in use", say so and offer fpa-setup to add it. Do not run it.

6. **Pass it on.** Pass "cadence: <x>, period: <y>" to every role you call, so that none of them asks again.

## Order of roles

**Daily**
1. First act on replies to earlier alerts. If "Pending approvals" lists items, run ai-fpa-analyst (daily) to check for APPROVE or REJECT replies and integrate the approved items. Then, if it set "Report due — Daily update", run ai-fpa-reporting-manager.
2. Run ai-financial-analyst (daily) to scan for new items.
3. If it set "Report due — Daily alert", run ai-fpa-reporting-manager to send the alert. Integrate nothing until the user approves.
4. **Internal data** (when the config's data mode is internal and a daily file is in 00_Inbox):
   - Run ai-financial-analyst (daily).
   - Then run ai-fpa-analyst (daily), which updates month-to-date and the run rate.
   - Then run ai-fpa-reporting-manager for the daily flash.
5. If nothing is new and no approvals arrived, stop: no file changes and no email.

**Monthly**
1. Run ai-financial-analyst, then ai-fpa-analyst, then ai-fpa-reporting-manager.
2. If the latest estimate did not move beyond the monthly threshold and there are no internal actuals, the Reporting Manager sends nothing. Its run record says "no material change".

**Quarterly**
1. List files in 00_Inbox that are not in "Processed filings". If there are none, stop without changing anything and without sending email.
2. Process filings oldest quarter first, one quarter at a time:
   - Run ai-financial-analyst.
   - If the log shows "Data held: Yes", stop. The analyst has already sent the held notice.
   - Business update with flash notes on: run ai-fpa-reporting-manager for the flash note.
   - Results: run ai-fpa-analyst, then ai-fpa-reporting-manager for the CFO pack.
   - Press release or presentation: run ai-financial-analyst only. It adds the quarter's operating KPIs and triggers no new review or pack.

**Yearly**
1. If the year's Q4 results are not yet in "Processed filings", run the quarterly order for Q4 first.
2. Then run ai-financial-analyst (yearly), ai-fpa-analyst (yearly, which includes the next FY budget when "Budget due" is set), and ai-fpa-reporting-manager (annual pack).

## Stop rules

- **Data held.** While "Data held: Yes" is set, monthly, quarterly and yearly runs stop. A daily run may still scan and alert, but integrates nothing.
- **Duplicates.** One report per cadence and period. Check "Run Records" before calling the Reporting Manager.
- **Finish.** End with a one-line summary per cadence and period handled. Never report a step as done if its upload or email failed.
