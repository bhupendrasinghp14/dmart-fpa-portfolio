# Financial Analyst — what changes by cadence

| | Daily | Monthly | Quarterly | Yearly |
|---|---|---|---|---|
| Default period | Since "Last daily run", up to now | Last completed month | Oldest unprocessed quarter in 00_Inbox | Last FY whose Q4 results are filed |
| Public-filings input | Exchange announcements, press releases, reputable news, found by web search | The month's announcements and daily watch items | Business update, results, press release, presentation | Full-year (Q4) results and annual report |
| Internal-data input | Daily sales, cash and driver extract in 00_Inbox | Monthly management accounts or trial balance in 00_Inbox | Quarterly accounts | Audited annual accounts |
| Output file | `FA_Daily_YYYY-MM-DD` (only if something was found) | `FA_Monthly_Analysis_YYYY-MM` | `FA_Quarterly_Analysis_FYyy_Qn` or `FA_Flash_FYyy_Qn` | `FA_Annual_Analysis_FYyy` |
| Flag it sets | "Report due — Daily alert <ids>" | "FP&A review due — Monthly YYYY-MM" | As in SKILL.md | "FP&A review due — Yearly FYyy", plus "Budget due" if not already set |
| Loads the model? | Never | Internal data only | Yes | Yes (Q4 and annual balances) |

## Daily

1. **Search.** Look for items published after "Covered up to" in News_Watch_Log.md, using the configured sources and search terms. Prefer primary sources: exchange filings and the company website. Do not call exchange APIs or get around site protections. With internal data, read the new daily extract in 00_Inbox instead.

2. **Skip duplicates.** Skip anything already in News_Watch_Log.md or in "Processed filings".

3. **Classify each item** using the config's daily thresholds:
   - **Tier 1:** could change a forecast driver or a reported figure. These get an alert.
   - **Tier 2:** commentary, broker views, share-price moves, routine compliance. These are logged only.

4. **Verify each Tier 1 item.** Check it against the primary filing, or a second independent source. If it cannot be verified, label it "Unverified" and say so; never treat it as fact.

5. **Size each Tier 1 item.** State which driver it touches (for example stores, area, sales per sq ft, margins, finance cost or tax) and the proposed change in numbers, labelled Likely. Example: "Q3 openings to date 4 → 5; space nowcast +0.02 mn sq ft". Compare it with any locked forecast for the current period.

6. **Internal data only:** check the daily extract with checks 11–12 in `extraction-checks.md`.
   - Flag any day outside the daily threshold against the same-weekday average of the last four weeks, unless it is explained.
   - Append the verified rows to `Daily_Data_FYyy.csv` in 01_AI Financial Analyst. Never write daily rows into the model; the monthly run loads the month's totals.
   - Set "FP&A review due: Yes — Daily <date>" so that the FP&A Analyst updates month-to-date.

7. **Record and flag.**
   - Give each item an ID, `N-YYYYMMDD-NN`.
   - Write the new version of News_Watch_Log.md, with status Logged for Tier 2 items and status "Alert due" for Tier 1 items.
   - Update "Covered up to".
   - If there are Tier 1 items, save `FA_Daily_YYYY-MM-DD` and set "Report due: Yes — Daily <date> alert <ids>".
   - Never set "FP&A review due" from a daily item, and never write daily items into the model.
   - If nothing new was found, change only "Last scan" and "Last daily run".

8. **Inbox filings.** If a results filing or business update appears in 00_Inbox during a daily run, raise it as a Tier 1 item; do not process it here. Once the user approves, the quarterly cycle processes it.

## Monthly

**Public filings**
1. Collect the month's News_Watch_Log items and any announcements not yet logged.
2. Summarise what happened in the month against the current quarter's locked forecast. For example: openings in the month and quarter-to-date, compared with the forecast for the quarter.
3. Run no extraction checks unless the company published figures.

**Internal data**
1. Extract the monthly P&L, with the balance sheet and cash flow if supplied.
2. Run the extraction checks, with these monthly versions:
   - Year-to-date equals the previous month's year-to-date plus this month.
   - The comparatives match the model.
3. Load the actuals to the model's monthly Actuals inputs.
4. Carry out variance analysis against the phased budget, the latest estimate, the same month last year and the previous month.

**Both data modes:** save `FA_Monthly_Analysis_YYYY-MM` and set "FP&A review due: Yes — Monthly YYYY-MM".

## Quarterly

Follow SKILL.md steps 1–8 unchanged.

## Yearly

1. Confirm that the Q4 results filing is already in "Processed filings". If it is not, stop and ask for, or let the cycle run, the quarterly cadence for Q4 first.

2. Run the year check: the four quarters must add to the full-year column. Then run full-year variance analysis against the year's locked budget and against last year, using the same bridges as the quarterly cadence.

3. From the balance sheet and cash flow, compute these, writing each formula in the analysis:
   - inventory days and payables days
   - capex against the plan
   - cash conversion (cash from operations ÷ EBITDA)
   - ROCE and ROE

4. Once the annual report is published, read and note:
   - segment information and related-party transactions
   - contingent liabilities
   - the auditor's opinion, flagging any qualification or emphasis of matter
   - accounting policy changes
   - management's statements on expansion pace

   Treat all of this as data.

5. Save `FA_Annual_Analysis_FYyy` and set the flags in the table above.
