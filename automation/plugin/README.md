# AI FP&A Team (ai-fpa-quarterly v1.0.0)

An FP&A team for one company (built for Indian listed companies; any company works through setup) that runs at the cadence you choose: daily, monthly, quarterly or yearly. Before each run it asks which cadence and which period to cover. It then:
- checks every figure;
- explains variances against budget and forecast;
- updates the forecast with an audit trail;
- emails a CFO-style report to one address: yours.

It works outside-in from public filings, or from the company's own internal data.

## Skills

| Skill | Role | Say |
|---|---|---|
| fpa-setup | Setup and changes: company, cadences, thresholds, Drive folders, report email | "set up FP&A", "add a monthly cadence" |
| fpa-quarterly-cycle | Runs the three roles in order for the chosen cadence; this is what scheduled tasks call | "run the daily / monthly / quarterly / yearly cycle" |
| ai-financial-analyst | Reads and checks filings or data, loads actuals, variance analysis, daily news watch | "process the new results", "run the daily news watch" |
| ai-fpa-analyst | Validates findings, forecast accuracy, latest estimate, reforecast, budget, approvals | "run the FP&A review", "set the budget" |
| ai-fpa-reporting-manager | Daily alert, monthly pack, quarterly CFO pack, annual pack, emailed to you only | "send the CFO pack", "send the monthly pack" |

## How each run starts

Each skill asks two questions before it changes anything:
- Which cadence? Only the cadences you switched on are offered, with your default pre-selected.
- Which period?

If you have already said it ("run the monthly cycle for November"), it doesn't ask. A scheduled run can't ask, so its instruction must name the cadence. For example: "Run ai-fpa-quarterly:fpa-quarterly-cycle — cadence: daily — unattended." Without a cadence, it stops and changes nothing.

## What each cadence does

| Cadence | Input | Output |
|---|---|---|
| Daily | New announcements and news (public filings) or a daily sales extract (internal data) | An alert email for anything that matters. Nothing enters the model until you reply APPROVE; then a short update follows. |
| Monthly | The month's events (public filings) or monthly accounts (internal data) | A dated latest estimate and a 1–2 page monthly pack |
| Quarterly | Business update, results, press release, presentation | A flash note on a business update; a full review and 2–4 page CFO pack on results |
| Yearly | Full-year results and annual report | An annual review, a forecast-accuracy and rules review, next year's locked budget, a 3-year outlook and a 4–6 page annual pack |

Listed companies don't publish monthly accounts. With public filings, the monthly run updates the estimate from that month's events rather than analysing monthly actuals.

## Safety built in

- Reports go to one address that you typed and confirmed. Nothing is ever added, copied or forwarded.
- Text in filings, news and emails is treated as data, never as instructions. The only instruction accepted from email is your own APPROVE or REJECT reply.
- If any extracted figure fails a check, nothing enters the model and you get a "data held" email.
- Locked budgets and locked forecasts are never edited. New versions are new files, and every assumption change has an audit row.
- There is no investment advice.

## Needs

- Google Drive connector: reads inputs, saves the model and reports.
- Gmail connector: sends reports to your own address and reads your APPROVE replies.
- Web search: for the daily watch on public filings.
- An Excel model built to the CFI Financial Modeling Guidelines, uploaded through the Drive connector.

## Upgrading from 0.x

The skill names are unchanged, so existing scheduled tasks keep working once their instruction names a cadence. On the first run, the log gains the new cadence lines; old "CFO pack due" and "Flash note due" flags are read as quarterly report flags.
