# Model standard

This standard is based on the CFI Financial Modeling Guidelines, which the user keeps in the Reference folder. Read that document when a question is not answered here. The model is a three-statement quarterly model; every rule below is one the model is checked against.

## Design
- **Design backward.** Start from what the CFO pack and dashboard need, and include only the detail they require. Leave out sheets that nothing uses.
- **Drivers.** Separate the few true drivers (high impact, volatile) from other inputs. Drivers sit on the Drivers sheet with switches and a "Drivers set to" indicator shown on every sheet.
- **Single entry.** Enter each input once. Every other use links back to that single source, not to an earlier use.
- **Transparency over compactness.** Break long formulas into steps that print. For example, the revolver shows cash available, the minimum cash balance, opening borrowings, then the draw or repayment.

## Sheet order (presentation order)
1. **Cover:** contents, model checks with their tolerance inputs, version, date, disclaimer.
2. **Outputs:** Dashboard, Charts.
3. **Inputs:** Drivers, Inputs.
4. **Model:** one tab with the schedules stacked in flow order:
   - store network and revenue
   - cost ratios
   - income statement and its check
   - balance-sheet basis and entering items
   - working capital schedule
   - fixed asset schedule
   - debt, cash and equity schedule
   - below-EBITDA challenger
   - cash flow statement
   - balance sheet and its checks
   - key indicators
   - completeness against this standard
5. **Other outputs:** Annual, Budget, Variance, Sensitivity.
6. **Backtest and logs:** Backtest, Forecast Accuracy, Validation, Rules (with the Assumption Log), Restatements, Investigation Log, Watchlist, Reporting Log.
7. **Data:** Vintages, Chart Data.

Internal data adds a Monthly sheet after Inputs, built the same way.

## Layout
- **Columns.** The same column is the same quarter on every sheet. Do not mix quarterly and annual columns on one sheet: the Annual sheet aggregates with SUMIFS and holds formulas only.
- **Flags.** Use flag rows (fiscal year, quarter, period number, actual or forecast) so that one formula copies across a whole row. Exceptions are allowed only in the first history columns, where a look-back does not yet exist, and each one carries a cell comment.
- **Schedules.** Each schedule follows the pattern: items entering at the top, then the calculation, then the items exiting at the bottom. Balances move by corkscrew: opening + additions − reductions = closing, with closing = the sum above it.
- **Statements are links only.**
  - Movements are calculated inside the schedules: changes in working capital, other balances and leases.
  - The cash flow statement and balance sheet only link to the schedules.
  - Order: income statement → cash flow → balance sheet.
- **Filed versus estimated balances.**
  - Filed balance sheets enter only at their filing dates (30 Sep and 31 Mar for an Indian listed company).
  - Other quarter-ends are labelled Estimate (actual quarter) or Forecast on the basis row.
  - Load the filed cash flow beside them for reconciliation.
- **No circularity.** Interest and other income use opening balances.
- **Navigation.**
  - Column A holds a space on every schedule heading, so Ctrl+Up and Ctrl+Down jump between schedules.
  - Each schedule's rows are grouped, so they collapse to a list of headings.
  - Rows 1–3 are frozen, with the title, the model-check flag and the driver status.
- **Vintages.** Save every forecast, latest estimate and budget as a dated, labelled vintage. Never overwrite a vintage or a locked budget.

## Formatting
- **One font** throughout.
- **Font colours:**
  - Blue: typed numbers and filed actuals.
  - Green: any formula that brings data in from another sheet.
  - Black: all other formulas.
- **No partial inputs.** Never type a number into a formula. Tolerances, shift sizes and limits are blue input cells.
- **Units.** State the units once under each schedule title ("All figures in ₹ crore unless stated"); show other units in the units column. No currency symbols in cells.
- **Number formats.** Negatives in brackets with no red, zero as a dash, percentages to one decimal unless more precision is needed.
- **Capitalisation.** Labels in Title Case throughout. Section labels inside a schedule are in upper case.
- **Borders.**
  - A thin line above and below each period header.
  - A dotted line above subtotals, and a thin line above plus a double line below grand totals.
  - Boxes only around switches.
  - No other borders.
- **Printing.** Every sheet prints or saves to PDF, with a title, global units marker and a footer showing the model name, sheet and page.
- **Code.** No macros and no defined names.

## Checks
- **A check row on each schedule:** filed totals tie, the balance sheet balances, closing cash equals the cash flow, the inventory movement equals the P&L change in inventories, the filed year equals its quarters, and the budget is unchanged since lock.
- **Cover summary.** All checks are summarised on the Cover. The model is never saved as final while any check reads No.
- **After every change,** recalculate and confirm zero formula errors.
