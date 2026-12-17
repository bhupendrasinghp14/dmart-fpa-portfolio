# Audit checklist

Audit mode has two halves. `scripts/audit_model.py` finds the mechanical problems; this checklist covers what needs reading and judgement. An audit is not complete until both halves are done.

## 1. Prepare
- Work on a copy. Never change the user's file during an audit.
- Recalculate the copy with the xlsx skill's `recalc.py`. Note the formula and error counts it reports.
- Run `python3 scripts/audit_model.py <copy> --out <folder>`. Options:
  - `--timeline-sheets` — sheets whose period columns must share one formula per row (default `Model,Inputs,Drivers`).
  - `--calc-sheets` — sheets that must hold no typed numbers in period columns (default `Model,Annual`).
  - `--skip-colour` — staging sheets exempt from the colour rule (default `Chart Data`).
  - `--allow` — literals allowed inside formulas (default `0,1,2,4,12,100,1000,10000`).
  Adjust the options to the model's own sheet names; say which options were used.

## 2. Read the script's result
| Status | Meaning | What to do |
|---|---|---|
| FAIL | Breaks the standard | Report it with its location and the fix |
| REVIEW | May be fine | Open each location and decide; report the decision and why |
| PASS | Mechanically fine | Still covered by the judgement review below |

Common REVIEW outcomes that are acceptable when explained: look-back windows (`period>=5` for a four-quarter average), unit conversions, rounding precision in a check, lookup keys. Not acceptable: a growth rate, margin, tolerance, rate or count of checks typed inside a formula.

## 3. Judgement review (read the model)
**Logic**
- Do the revenue drivers explain revenue, and does the model reproduce filed revenue and profit in every actual quarter?
- Are forecast rules stated somewhere visible (Drivers notes or a Rules sheet), and do the formulas do what the notes say?
- Do depreciation, interest and other income use opening balances (no circularity)?
- Does every balance roll forward by corkscrew, and do the statements only link to the schedules?
- Is the status flag safe: can a quarter with no filed data ever count as actual?
- Are the scenarios meaningfully different, and is each lever's range justified (for example by backtest error)?

**Data**
- Pick five figures at random from Inputs and trace each to its document and page.
- Check that filed balance sheets enter only at their filing dates, and estimates are labelled.
- Check restatements: comparative columns in later filings match the model, or the restatement is noted.

**Presentation**
- Sheet order and contents match the standard; nothing is unused.
- Render the Cover, Drivers, Model and any output sheet to images and look at them: headers, lines, units, nothing cut off, no stray borders or fills.
- Labels are Title Case, units stated once per schedule, negatives in brackets.

**Checks**
- Every check on the Cover reads Yes, and each one would actually fail if its thing went wrong (stress mode proves this; at least run the tamper tests).

## 4. Report
Write `Audit_<model name>_<date>.md` (or a doc if the user prefers) with:
1. One-line result: pass, pass with notes, or fail; formulas, errors and checks.
2. A table of findings: rule, status, location, what is wrong, the fix, and severity (must fix / should fix / note).
3. The REVIEW decisions with reasons.
4. What was not checked.

Fixes go into a new version of the model only when the user asks; the old version is kept.
