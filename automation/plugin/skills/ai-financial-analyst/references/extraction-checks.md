# Extraction and checks

Indian results filings are often scanned, and their text layer has typical errors:
- brackets read as the digit 1 ("12,205.131" for "(2,205.13)");
- dropped or doubled separators ("9349" for "93.49", "1.14648" for "1,146.48");
- stray characters ("15,_248.89");
- numbers on a separate line from their label;
- a whole column shifted by one.

Never trust a single reading. Every figure must pass the checks below before it enters the model.

## How to read a page
1. Use the layout text first. If a line has the wrong number of figures, read the same page in raw text order, then from the page image.
2. Every value in these filings has two decimals. Read the digits and place the decimal point two places from the right; then confirm the value with a check below.
3. When a figure is fixed by an identity or by another filing, record which one it was in a note beside the figure. Never write "read from the page image" unless the image was actually read.

## What to extract

**Results filings (every quarter)**
- P&L lines:
  - revenue from operations
  - other income
  - purchases
  - change in inventories
  - employee benefits
  - finance costs
  - depreciation and amortisation
  - other expenses
  - total expenses
  - profit before tax
  - current tax
  - deferred tax
  - tax of earlier periods
  - net profit
- Every column shown: current quarter, previous quarter, same quarter last year, year-to-date and full year.

**Half-year (Q2) and annual (Q4) filings**
- The balance sheet, both columns. Group the lines into the model's lines:
  - net block (PPE, right-of-use, investment property, intangibles)
  - capital work-in-progress
  - inventories
  - trade receivables
  - cash and equivalents
  - investments and other bank balances
  - other assets
  - trade payables
  - borrowings (commercial paper, loans, overdraft)
  - lease liabilities
  - other liabilities and provisions
  - total equity
  - total assets and total equity and liabilities, as filed
- The cash flow statement:
  - net cash from operating, investing and financing activities
  - purchase of property and equipment
  - net change in cash
  - opening and closing cash
  - any bank overdraft netted in cash

**Basis.** Take standalone and consolidated statements only as the config says. Confirm from each page's heading which statement it is.

## P&L checks (all must pass)
1. **Statement identity:** the company name, basis and period end date match what is expected.
2. **Totals:**
   - The expense lines add to total expenses.
   - Revenue + other income − total expenses = profit before tax.
   - Profit before tax − taxes = net profit.
   - Each column is checked on its own, within the configured tolerance.
3. **Cross-filing:** the previous-quarter and last-year columns match the figures already in the model. A mismatch is either a reading error (re-read the page) or a restatement (record it in the Restatements log and escalate).
4. **Year check:** in Q4 filings, the four quarters add to the full-year column.
5. **Range:** a line that moves more than 50% from the previous quarter without an explanation in the filing is re-read. Hold the data only if the re-read confirms an unexplained jump.

## Balance sheet and cash flow checks (all must pass)
6. **Section totals:** the lines in each section add to the filed totals for non-current assets, current assets, equity, non-current liabilities and current liabilities.
7. **Balance:** total assets = total equity and liabilities, for both columns.
8. **Comparatives:** the comparative column equals the same date in the earlier filing.
9. **Cash identity:**
   - operating + investing + financing = net change in cash;
   - opening + net change = closing;
   - closing cash = balance-sheet cash minus any bank overdraft.
10. **Links to the P&L:**
    - Profit before tax and depreciation in the cash flow equal the sum of the quarters they cover.
    - The movement in inventories between filed dates equals minus the sum of "change in inventories" over those quarters.

## Daily and monthly data (internal data mode)
11. **Format:** the file has the configured columns and units, one row per date, with no duplicate or missing dates.
12. **Totals:** the totals tie, and month-to-date equals the sum of the days in the month.
13. **Reconciliation:** when the monthly accounts arrive, the month's daily figures reconcile to them within tolerance. The monthly figure wins, and the difference is recorded.

## Recording
Record the results in `Extraction_Check_<period>`. For each figure, record:
- the period, line and value;
- the document and page;
- the check results;
- any fix and the evidence for it;
- whether the user confirmed it.
