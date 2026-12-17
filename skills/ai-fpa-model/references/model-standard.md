# Model standard

Based on the CFI Financial Modeling Guidelines. If the user has the CFI guide, read it when a question is not answered here. Every rule below is checked by `scripts/audit_model.py` (mechanical rules) or `references/audit-checklist.md` (rules that need judgement).

## Design
- **Design backward.** Start from the outputs the user needs (the forecast, the three statements, a dashboard or pack), and include only the detail they require. A sheet nothing uses is removed.
- **Drivers.** Separate the few true drivers (high impact, volatile) from other inputs. Drivers sit on the Drivers sheet with the switches; rows 2–3 of every sheet show the model-check flag and what the drivers are set to.
- **Single entry.** Each input is typed once. Every other use links back to that cell, never to an earlier use. The timeline is typed once (on Inputs) and every other timeline sheet links to it.
- **Transparency over compactness.** Break long formulas into steps that print. Example: the revolver shows cash before financing, minimum cash, opening borrowings, then the draw or repayment.

## Sheets and order
CFI print order: Cover → outputs → drivers → inputs → model → supporting sheets.

| Position | Sheet | Needed |
|---|---|---|
| 1 | **Cover:** contents, model checks with their tolerance inputs, version, date, disclaimer | Always |
| 2 | **Dashboard, Charts:** outputs for readers | When someone reads outputs outside the Model sheet |
| 3 | **Drivers:** switches, scenario levers, operating drivers | Always |
| 4 | **Inputs:** the typed timeline, filed history with sources, input checks | Always |
| 5 | **Model:** one tab, schedules stacked in flow order (below) | Always |
| 6 | **Annual, Budget, Variance, Sensitivity** | When the user's workflow uses them |
| 7 | **Backtest and logs** (forecast accuracy, validation, assumption log, restatements, investigation log, watchlist, reporting log) | When the model runs in a recurring FP&A cycle |
| 8 | **Data:** vintages, chart data | When forecasts are versioned or charts need staging |

Model sheet, in flow order:
1. Timing (links to Inputs)
2. Revenue build (the business's own drivers)
3. Cost build, then the income statement and its check
4. Balance-sheet basis (Filed / Estimate / Forecast) and the items entering the schedules
5. Working capital schedule
6. Fixed asset schedule
7. Equity schedule
8. Debt and cash schedule (with the revolver)
9. Any challenger method being tracked
10. Cash flow statement
11. Balance sheet and its checks
12. Key indicators
13. Check summary (and the completeness check, if used)

## Timeline
- **Default:** 12 history quarters ending with the last reported quarter, plus 8 forecast quarters. The user can change both at the start of a build.
- **Columns:** the same column is the same quarter on every timeline sheet. Never mix quarterly and annual columns on one sheet; an Annual sheet aggregates with SUMIFS and holds formulas only.
- **Flags:** rows for period label, fiscal year, fiscal quarter, period number and status (Actual / Forecast). A quarter is Actual only if it is on or before the last-actual switch **and** has filed data, so moving the switch can never turn an empty quarter into an actual.
- **Opening balances** come from the filed balance sheet at the start of the first history column.

## Layout
- **One formula per row.** The same formula runs across every period column of a row. Exceptions are allowed only in the first columns, where a look-back or prior quarter does not exist yet; the first exception cell carries a comment saying why.
- **Schedules:** items entering at the top, then the calculation, then the items leaving at the bottom. Balances move by corkscrew: opening + additions − reductions = closing, with closing = SUM of the rows above it.
- **Statements are links only.** Movements are calculated inside the schedules; the cash flow statement and balance sheet only link to them. Order: income statement → cash flow → balance sheet.
- **Filed versus estimated balances.** Filed balance sheets enter only at their filing dates (for an Indian listed company, 30 Sep and 31 Mar). Other quarter-ends are labelled Estimate (actual quarter) or Forecast on the basis row. The filed cash flow sits beside them for reconciliation.
- **No circularity.** Interest and other income use opening balances. Any memo line that needs "cash before borrowings" sums its components; it never subtracts borrowings from a total that already contains them.
- **Navigation:** column A holds a single space on every schedule heading, so Ctrl+Up and Ctrl+Down jump between schedules. Each schedule's rows are grouped (summary row above) so the sheet collapses to its headings. Rows 1–3 are frozen: title, model-check flag, driver status.
- **Vintages:** every forecast, latest estimate and budget is saved as a dated, labelled vintage. A vintage or a locked budget is never overwritten.

## Formatting
- **One font** throughout (house style: Open Sans 12; change it in `fpa_style.py`).
- **Font colours:**
  - Blue (`3271D2`): every typed number, including filed actuals and switches.
  - Green (`008000`): any formula that brings data in from another sheet.
  - Black: all other formulas.
  - Text results (Yes/No, Actual/Forecast, period labels) are exempt.
- **No partial inputs:** a number that is an assumption is never typed inside a formula. Tolerances, shift sizes, limits and rates are blue input cells. Unit conversions (/1000, ×10,000 for basis points), look-back windows tied to a stated rule, and lookup arguments may stay, with a note where they are not obvious.
- **Units:** stated once under each schedule title ("All figures in ₹ crore unless stated"); other units go in the units column. No currency symbols in number cells.
- **Number formats:** negatives in brackets with no red; zero shows as a dash; percentages to one decimal unless more precision is needed.
- **Capitalisation:** labels in Title Case; section labels inside a schedule in UPPER CASE.
- **Borders, and no others:**
  - a thin line above and below each period header;
  - a dotted line above subtotals;
  - a thin line above and a double line below grand totals;
  - a box around each switch.
- **No fill in column A.** A light band marks schedule headings from column B.
- **Printing:** every sheet fits to page width, repeats rows 1–3, and has a footer with the model name, sheet and page.
- **Code:** no macros and no defined names.

## Checks
- **Check rows** wherever the model can test itself: filed totals tie, the model reproduces filed profit, schedules reproduce filed balances, the balance sheet balances in every quarter, cash-flow closing cash equals balance-sheet cash, inventory movement equals the P&L change in inventories (where reported), a filed year equals its quarters, the budget is unchanged since lock, the last-actual switch is within the reported data.
- **Cover summary:** every check shows Yes or No on the Cover against blue tolerance inputs, with an "All Checks Passed" cell that compares the count of Yes with the count of checks (no typed count).
- **Never final while any check reads No.** After every change: recalculate, confirm zero formula errors and all checks Yes.
