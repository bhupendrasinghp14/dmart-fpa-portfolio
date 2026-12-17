# Build guide

How to build a new model to `model-standard.md`. Work in the seven stages below, in order. **Do not start a stage until the previous stage's pass check holds.** A pass check is a cell in the model, not a judgement.

Write the model with a Python build script that imports `scripts/fpa_style.py`, so the workbook can be rebuilt in one run after any change. `examples/build_example_model.py` is a complete worked example (fictional company, 12 + 8 quarters); read it before writing a new build script, and reuse its patterns rather than its numbers.

## Before the build: agree the shape
Settle these with the user (ask only for what is missing):
- **Company and basis:** standalone or consolidated, and the reporting currency and units (for example ₹ crore).
- **Timeline:** default 12 history quarters ending at the last reported quarter, plus 8 forecast quarters. Note when the horizon ends mid-year (for an April–March year, 8 quarters from Q3 ends at Q2); label any part-year total as such.
- **Revenue drivers:** the 2–4 operating drivers that explain revenue for this business. See "Choosing drivers" below.
- **Scenarios:** Base, Upside, Downside, and which levers move in each.
- **Outputs:** which optional sheets (Dashboard, Annual, Budget, Variance, Sensitivity, logs) are needed. Default: none beyond Cover, Drivers, Inputs and Model.
- **Data:** where the filings are. Data is only ever from documents the user provides or official public filings.

## Stage 1 — Timeline and inputs
- Type the timeline once on Inputs (`timing()`); Drivers and Model link to it (`timing_link()`).
- Load the history: P&L every quarter; balance sheets at their filing dates; cash flows at their filing dates; operating KPIs (stores, area, units, subscribers…). Follow `data-extraction.md`; record the document and page for every figure in a note.
- Add input checks on Inputs: each filed P&L ties to its totals; each filed balance sheet balances.
- **Pass:** every input check is zero within tolerance, and every figure has a source.

## Stage 2 — Revenue, costs and the income statement
- Revenue build from the drivers. In actual columns every line is `IF(actual, filed, forecast rule)`, so one formula runs across the row.
- Cost ratios from a stated rule (for example the trailing four-quarter average of each cost as % of revenue), with the look-back guarded by the period number in early columns.
- Income statement down to profit after tax. Depreciation, finance cost and other income use **opening** balances from the schedules (stage 3–4) in forecast columns.
- **Pass:** the model reproduces filed profit before tax and profit after tax in every actual quarter (check row, largest difference within tolerance).

## Stage 3 — Working capital and fixed assets
- Working capital: days in actual quarters = balance ÷ (cost or revenue) × days in quarter; forecast balances = days × flow ÷ days in quarter. Inventory and payables on cost of goods sold, receivables on revenue (or the company's own convention).
- Where balance sheets are filed only half-yearly, actual quarters without a filed balance are estimated from days and labelled Estimate on the basis row.
- Fixed assets as a corkscrew: opening + capex − depreciation (± disposals) = closing. Forecast capex from a driver the business explains (capex per new store, capex intensity, guidance), smoothed if quarterly capex is lumpy.
- **Pass:** schedules reproduce every filed balance at its filing date; where the P&L reports "change in inventories", the inventory movement between filed dates equals minus its sum.

## Stage 4 — Equity, debt and cash, then the statements
- Equity corkscrew: opening + profit − dividends ± other movements = closing.
- Debt and cash: cash before financing (opening cash + operating cash + investing cash + lease and equity flows) → minimum cash (blue input) → opening borrowings → draw / (repay) = MAX(minimum cash − cash before financing, −opening borrowings) → closing borrowings and closing cash. In actual quarters the draw is the filed change.
- Cash flow statement and balance sheet **link only** to the schedules.
- **Pass:** the balance sheet balances in every quarter, and closing cash in the cash flow equals balance-sheet cash in every quarter. This is the hardest stage; when it fails, find the first column with a difference and trace that one quarter's cash flow line by line.

## Stage 5 — Scenarios, switches and sensitivity
- Scenario switch (drop-down, boxed) chooses each lever's live row with CHOOSE or INDEX; a last-actual switch lets the model replay from an earlier quarter.
- Optional: a sensitivity table with each shift size as a blue input.
- **Pass:** Upside > Base > Downside on profit; moving the last-actual switch back keeps the balance sheet balanced and all checks Yes.

## Stage 6 — Cover, outputs and formatting
- Cover: contents, every check as Yes/No against blue tolerance inputs, "All Checks Passed" (count of Yes = count of checks), version, date, disclaimer.
- Any outputs the user asked for (dashboard, charts, annual view), built only from Model links.
- Call `finish(wb)` last: it groups schedules, clears column A fill and re-applies the colour rule.
- **Pass:** recalculated with zero formula errors; all checks Yes.

## Stage 7 — Prove it
- Run **audit mode** on the recalculated file: no FAIL; every REVIEW item explained.
- Run **stress mode** with the standard test set: every run behaves as expected, and every deliberate tamper trips its check.
- Render the main sheets to images and look at them: headers, lines, colours, nothing cut off.
- Only then call the model final.

## Choosing drivers
Revenue drivers should be things the company reports and management talks about:

| Business | Typical revenue build |
|---|---|
| Store retail | stores × average retail area × sales per sq ft; store additions per quarter |
| Consumer goods | volume growth × price/mix growth, by segment if reported |
| IT services | headcount × utilisation × revenue per employee, or deal wins and growth by vertical |
| Banks and lenders | average loan book × yield; separate fee income (use a lender-specific balance sheet) |
| Manufacturing | capacity × utilisation × realisation per unit |
| Subscriptions | subscribers × revenue per user; churn and additions |

If the company does not report a driver, do not invent it: use the closest reported proxy and say so in a note.

## Patterns that avoid known mistakes
- **Look-backs in early columns:** guard with the period number (`IF(period>=5, …, "")`) and put a comment on the first guarded cell.
- **Lumpy capex:** use a rolling average of the driver (for example store additions over four quarters), not one quarter.
- **Below-EBITDA lines tied to revenue:** in a deep downturn this overstates depreciation; a balance-sheet-driven alternative can be added behind a switch and tracked until it proves itself on new quarters.
- **Opening balances:** first column links to the filed balance sheet with a comment; never type an opening balance on the Model sheet.
- **Placeholders for rows not yet written:** write the formula once the target row exists (the example fills `{BOR}` and `{CASH}` placeholders after the debt schedule is built).
- **Text in formulas:** Yes/No, Actual/Forecast and period-label results are exempt from the colour rule; it applies to numbers.
