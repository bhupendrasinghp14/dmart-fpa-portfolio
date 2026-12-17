# Reporting Manager — report formats by cadence

| | Daily alert | Daily update | Monthly pack | Quarterly flash / CFO pack | Annual pack |
|---|---|---|---|---|---|
| Trigger | "Report due — Daily … alert" | "Report due — Daily … update" | "Report due — Monthly" | "Report due — Quarterly … flash / pack" | "Report due — Yearly" |
| File | `RM_Daily_Alert_YYYY-MM-DD.md` | `RM_Daily_Update_YYYY-MM-DD.md` | `RM_Monthly_Pack_YYYY-MM` (.docx and PDF) | `RM_Flash_FYyy_Qn.md` / `RM_CFO_Pack_FYyy_Qn` (.docx and PDF) | `RM_Annual_Pack_FYyy` (.docx and PDF) |
| Subject | "<Company> FP&A — ALERT <ids>: <short title>" | "<Company> FP&A — INTEGRATED <ids>" | "<Company> FP&A — <Mon YYYY> monthly pack" | "<Company> FP&A — FYyy Qn flash note / CFO pack" | "<Company> FP&A — FYyy annual pack" |
| Length | One screen | Five lines | 1–2 pages | Five lines / 2–4 pages | 4–6 pages |

## Daily alert (sent before anything is integrated)

For each Tier 1 item, give:
- its ID;
- what was published and when, with the primary source link (or "Unverified", and why);
- why it matters: which driver it touches;
- the exact proposed change, in numbers, labelled Likely;
- the files that would change, and which skills will run.

Add a one-line reminder for any item still unanswered after 3 days, but only once.

End with: "To integrate, reply with a first line of APPROVE followed by the IDs (or APPROVE ALL). To skip, reply REJECT followed by the IDs. Nothing changes until you reply."

Never send a "nothing happened" email.

## Daily update (after approved items are integrated)

Five lines:
1. What changed.
2. The new value against the locked forecast.
3. The files written.
4. Any filing passed to the quarterly or yearly cycle.
5. What is still pending.

## Daily flash (internal data)

Five lines, emailed every day or only on exceptions, as the config says:
1. Yesterday's figure against plan.
2. Month-to-date against the phased budget.
3. Run-rate month-end projection.
4. Exceptions flagged by the analyst.
5. Anything held.

Subject: "<Company> FP&A — Daily flash <date>". Save as `RM_Daily_Flash_YYYY-MM-DD.md`.

## Monthly pack (1–2 pages)

1. **Headline:** the latest estimate (LE) for the year, and how far it moved since the last LE, in numbers.
2. **Scorecard:** LE against the locked budget and the previous LE, for revenue, EBITDA and margin, PAT, and the key operating KPIs.
   - Internal data adds month, quarter-to-date and year-to-date actuals against the phased budget and last year.
3. **What moved the LE:** a bridge, with causes labelled Confirmed or Likely.
4. **Events in the month:** items integrated from the daily watch.
5. **Risks and watch items** for the rest of the quarter.
6. **Data notes**, including the outside-in disclaimer where it applies.

Charts, at most two: LE against budget by quarter, and an LE movement bridge.

## Quarterly

- **Flash note:** five lines:
  1. Revenue and growth.
  2. Operating KPIs, such as store count and additions.
  3. Comparison with the forecast for the quarter.
  4. Anything unusual.
  5. When full results are expected.
- **CFO pack:** follow `cfo-pack.md`.

## Annual pack (4–6 pages)

1. **The year in one sentence,** with the number.
2. **Full-year scorecard** against the locked budget and last year: P&L lines, margins and operating KPIs.
3. **Revenue and margin bridges for the year,** with causes labelled.
4. **Balance sheet and cash:**
   - inventory and payables days
   - capex against plan
   - cash conversion
   - ROCE and ROE
   - any auditor or annual-report items flagged
5. **Forecast accuracy for the year,** by vintage and horizon, plus any proposed rule change (which awaits the user's agreement).
6. **Next year's locked budget,** with its key drivers, and the three-year Base, Upside and Downside outlook.
7. **Risks, opportunities and actions** management could consider.
8. **Data notes and disclaimer.**

Charts, three or four:
- the four quarters against budget;
- the annual revenue or margin bridge;
- forecast error by vintage;
- the multi-year trend of revenue and EBITDA margin.
