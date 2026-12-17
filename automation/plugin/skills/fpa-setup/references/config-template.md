# Company_Config.md
Configuration status: Incomplete

Fields marked * are required. "Suggested" values need the user's acceptance.

## Company
- Company name and NSE symbol*
- Business model and main revenue drivers*
- Reporting basis for the model* (suggested: standalone for the core business, with consolidated as a reconciliation line)
- Subsidiaries treated separately (for example, an e-commerce arm)

## Calendar
- Financial year* (suggested: April to March)
- Period labels*:
  - Daily: YYYY-MM-DD
  - Monthly: YYYY-MM (suggested: also show the FY month, for example "2026-12 (FY27 M9)")
  - Quarterly: FYyy_Qn (suggested: Q1 = Apr–Jun; FYyy = the year ending March 20yy)
  - Yearly: FYyy
- Expected filing pattern* (for example: a business update in the first week after quarter-end, results about 10 days later, and the annual report before the AGM)

## Cadence
- Cadences in use* (any of: daily, monthly, quarterly, yearly). Suggested for public filings: daily, quarterly and yearly.
- Default cadence* (suggested: quarterly). This is only pre-selected when a skill asks; skills still ask before each run.
- Data mode*:
  - Public filings (outside-in), or
  - Internal data (the company's own daily and monthly files).
- Inputs for each cadence in use*:
  - Daily:
    - Public filings: exchange announcements, company press releases, reputable news.
    - Internal data: the daily sales, cash and driver extract placed in 00_Inbox.
  - Monthly:
    - Public filings: that month's announcements and daily watch items.
    - Internal data: monthly management accounts or a trial balance in 00_Inbox.
  - Quarterly: business update, results, press release, investor presentation.
  - Yearly: full-year (Q4) results and the annual report.
- Daily sources and search terms (public filings; suggested: NSE and BSE announcement pages, the company website, two national business papers)
- Approval before integrating* (suggested: yes; daily items enter the model only after the recipient replies "APPROVE <id>")
- Scheduled runs: which cadences run on a schedule, and when (suggested: daily at 13:13 and 23:13 IST, monthly on the 3rd, quarterly and yearly when a filing lands)

## Sources
- Document types used*: results, business update, press release, investor presentation, annual report
- Figures taken from each type*
- Units* (suggested: ₹ crore, as filed)

## KPIs
- Operating KPIs* (for a retailer: store count, store additions, retail area, revenue per sq ft, growth at stores two years and older)
- Financial KPIs* (suggested: revenue growth, gross margin, employee cost %, other expenses %, EBITDA margin, PAT margin)
- Yearly extras (suggested: inventory days, payables days, capex, cash conversion as cash from operations ÷ EBITDA, ROCE, ROE)

## Thresholds
### Daily
- Alert items* (suggested, Tier 1):
  - results or business update
  - restatement
  - store or capacity opening or closure
  - board-meeting date for results
  - borrowing or commercial paper above ₹100 crore
  - rating change
  - CEO, MD or CFO change
  - tax or regulatory order above ₹10 crore
  - capex or land purchase above ₹100 crore
  - merger or subsidiary change
- Internal data: daily sales against the same weekday average of the last four weeks (suggested: ±15%)

### Monthly
- Latest-estimate change that triggers a report (suggested: FY revenue ±1% or FY EBITDA ±3% against the previous estimate)
- Internal data: month revenue against the phased budget (suggested: ±3%), and cost lines (suggested: ±10%)

### Quarterly
- Revenue variance against forecast* (suggested: ±2%)
- Margin variance* (suggested: ±50 bps on gross and EBITDA margin)
- Cost-line variance* (suggested: ±10%, and at least 0.5% of quarterly revenue)

### Yearly
- Full-year variance against the locked budget (suggested: revenue ±2%, EBITDA ±5%, PAT ±10%)
- Working-capital days movement (suggested: ±3 days)

### All cadences
- Extraction tolerance* (suggested: ₹0.10 crore for totals that should add up)
- Escalation* (suggested: PAT against budget beyond ±10%, or a restated prior-period figure)

## Forecast and budget
- Model file name in 02_AI FP&A Analyst*
- Forecast horizon* (suggested: the rest of the current FY plus the next FY; the yearly run adds a three-year outlook)
- Base, Upside and Downside definitions*
- Budget rule* (suggested: set once by the yearly run after Q4 results, from the latest base case, then locked for the year)
- Latest estimate rule (suggested: the monthly run saves a dated latest estimate; locked budgets and locked forecasts are never edited)
- Persistence rule for assumption changes* (suggested: seen in two consecutive quarters, or a change the company has confirmed; daily and monthly runs gather evidence but change only current-quarter event drivers, such as confirmed store openings)

## Reporting
- Report recipient* (one address, the user's own)
- When each cadence emails*. Suggested:
  - Daily: an alert only when a Tier 1 item is found, then a short update after integration; never a "nothing happened" email.
  - Monthly: a 1–2 page pack.
  - Quarterly: a flash note on a business update, and a 2–4 page CFO pack on results.
  - Yearly: a 4–6 page annual pack.
- Format* (suggested: PDF attached, five-line summary in the email body)

## Tools
- Google Drive connector*
- Gmail connector*
- Web search (daily cadence on public filings)

# Department_Log.md (create with exactly these parts)

## Status
- Configuration: Complete or Incomplete
- Cadences in use: <from config>
- Last daily run: none
- Last monthly run: none
- Last quarterly run: none
- Last yearly run: none
- Last filing processed: none
- Last quarter with full results: none
- Data held: No
- FP&A review due: No
- Budget due: No
- Escalation: None
- Report due: No
- Pending approvals: none
- Locked budget: none
- Latest forecast version: none
- Latest estimate: none
- Next required role: Financial Analyst

How flags are written:
- Flags that carry work name the cadence and period, for example "FP&A review due: Yes — Quarterly FY27_Q3" or "Report due: Yes — Daily 2026-12-13 alert N-20261213-01".
- Several pending items are separated by "; ".

## Processed filings
| Filing | Drive file ID | Cadence | Period | Type | Processed on | Result |
|---|---|---|---|---|---|---|

## Run Records
| Run date | Cadence | Period | Role | Summary | Files |
|---|---|---|---|---|---|

# News_Watch_Log.md (daily cadence)
- Last scan: <date and time>
- Covered up to: <date>

| ID | Published | Source | Item | Tier | Status | Alert email id | Result |
|---|---|---|---|---|---|---|---|

Status is one of: Logged, Alerted, Approved, Rejected, Integrated, Expired.
