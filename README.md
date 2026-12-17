# DMart FP&A Portfolio

A quarterly FP&A model of **Avenue Supermarts Ltd (DMart, standalone)** built from public filings, plus an AI-assisted FP&A workflow that runs the quarterly close: checking the results, analysing variances, reforecasting and writing a CFO pack.

![Dashboard](docs/dashboard.png)

## What is in this repository

| Folder | What it holds |
|---|---|
| [`model/`](model) | `DMart_Quarterly_Model.xlsx`: three-statement quarterly model, 12 quarters reported (Q3 FY24–Q2 FY27) and 8 forecast (Q3 FY27–Q2 FY29) |
| [`docs/`](docs) | Model walkthrough (every sheet, index and a one-page management summary) and every forecast assumption explained in plain language |
| [`automation/plugin/`](automation/plugin) | `ai-fpa-quarterly`: a Claude plugin that acts as a small FP&A team (Financial Analyst, FP&A Analyst, Reporting Manager), run daily, monthly, quarterly or yearly |
| [`automation/sample-outputs/`](automation/sample-outputs) | What one quarterly run produced for Q2 FY27: analyst note, FP&A review and CFO pack |
| [`skills/ai-fpa-model/`](skills/ai-fpa-model) | A Claude skill that builds, audits and stress-tests three-statement quarterly models against a CFI-based standard |

## The model at a glance

- **Revenue** = average retail area × sales per sq ft, driven by store openings.
- **Costs** as ratios of revenue give EBITDA and profit; depreciation follows fixed assets and interest follows borrowings and leases.
- **Schedules**: working capital (inventory, receivable and payable days), fixed assets (≈₹58 cr capex per new store), equity, and a revolver that keeps ₹175 cr minimum cash.
- **Statements**: linked cash flow and balance sheet that balance in every quarter and every scenario.
- **Analysis**: Base / Upside / Downside scenarios, a locked FY27 baseline with variance analysis and an EBITDA margin bridge, and Excel Data Table sensitivities.
- **Checks**: seven Yes/No integrity checks on the Cover; all pass.

| Base case (₹ crore) | FY26 A | FY27 E | FY28 E |
|---|---:|---:|---:|
| Revenue | 66,968 | 78,741 | 91,268 |
| EBITDA | 5,255 | 6,049 | 7,102 |
| Profit after tax | 3,224 | 3,578 | 4,215 |
| Stores at year end | 500 | 586 | 672 |

Key findings: H1 FY27 PAT came in 8.8% below the locked baseline, mostly because other expenses rose faster than sales (34 of the 48 bps Q2 margin gap). A 25 bps move in gross margin or other expenses shifts H2 FY27 EBITDA by about ₹103 cr. See the [management summary](docs/management_summary.png) and the [assumptions page](docs/DMart_Forecast_Assumptions_Explained.pdf).

## The automation

The plugin splits FP&A work into three roles that hand off through a shared log:

1. **Financial Analyst** reads a new filing, extracts and checks every figure, loads only verified actuals and explains the variances.
2. **FP&A Analyst** recomputes those findings, tracks forecast accuracy, updates assumptions behind an audit trail and reforecasts three scenarios.
3. **Reporting Manager** validates every number against the model, decides the one story that matters and emails a CFO pack to a single configured address.

Safety rules are built in: data that fails a check is held, budgets and forecasts are never edited once locked, and nothing is integrated without an approval reply. The sample outputs come from the automation's own model (v1.6), whose depreciation and interest rules differ slightly from the Excel model here, so its FY27 PAT is ₹3,598 cr rather than ₹3,578 cr.

**Install:** add `automation/plugin` as a plugin in Claude and run `fpa-setup` first. Add `skills/ai-fpa-model` as a skill to build, audit or stress-test a model.

## How it was built

I built the Excel model myself from DMart's quarterly results and business updates, following CFI financial modelling guidelines. I used Claude to speed up formatting, the presentation pack and the automation workflow.

## Disclaimer

Outside-in analysis from public filings only. The FY27 baseline is the model's own forecast locked before the year began, not company guidance or budget. Nothing here is investment advice.

## Author

**Bhupendra Singh**, ACCA Affiliate, FMVA · [LinkedIn](https://www.linkedin.com/in/bhupendra-singh-1b1486204)

Code and skills are under the [MIT License](LICENSE).
