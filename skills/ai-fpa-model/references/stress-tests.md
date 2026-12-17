# Stress tests

Stress mode proves the model responds correctly to fictional numbers and that its checks catch errors. `scripts/stress_run.py` runs every test on a copy: it changes the inputs, recalculates, reads the outputs and the model's own checks, and compares them with what should happen. The user's file is never changed.

## 1. Map the model
Find, by reading the model (not by guessing):
- the switches (scenario, last actual, method switches) and the values each accepts;
- the main driver inputs (growth, margin, days, capex, minimum cash, rates);
- one filed input of each kind (revenue, a balance-sheet line, cash) in the last actual column;
- the outputs to watch: revenue, profit after tax, closing cash and closing borrowings in the first and last forecast quarters, and the largest balance-sheet and cash differences;
- the Cover check labels and values, and the "All Checks Passed" cell.

## 2. Write the spec
A JSON file next to the model. The format is in the header of `scripts/stress_run.py`; two complete examples are in `examples/`:
- `stress_spec_example.json` — for the fictional model built by `examples/build_example_model.py`;
- `stress_spec_dmart.json` — a real 22-test set for a store-retail model (DMart).

## 3. The standard test set
Use every test that fits the model. Expected results are what a correct model must do.

| Group | Test | Expected |
|---|---|---|
| Baseline | No change | Zero errors; all checks Yes |
| Scenarios | Each scenario | Profit moves the right way; balances; all checks Yes |
| Switches | Each method switch, then all switches together | Runs clean; balances |
| Replays | Last-actual switch moved back to several earlier quarters | Balances in every quarter; all checks Yes |
| Fictional drivers | Large changes: growth, margin ±, capex ×5, store or unit additions overrides | Outputs move the right way; no errors |
| Extremes | Revenue or margin collapse (losses); minimum cash 0 and very high; tax 0 | No errors; balances; cash never below minimum; borrowings never negative |
| Invariance | A change that should not move results (for example days in a quarter where balances are converted consistently) | Outputs unchanged |
| Tampers | Wrong filed revenue, wrong filed balance-sheet line, wrong filed cash, edited locked budget | The specific check meant to catch it reads No, and All Checks Passed reads No |
| Out of range | Last-actual switch beyond the reported data | Its check reads No; no formula errors |

A test that edits Base levers may correctly turn a "base matches engine" type check to No; assert that check explicitly rather than requiring all checks Yes.

## 4. Run and read
```
python3 scripts/stress_run.py spec.json --out stress_out [--recalc <xlsx skill>/scripts/recalc.py] [--keep]
```
- `stress_out/stress_report.md`: one row per test with PASS or the reason for FAIL, plus the watched outputs.
- A FAIL is either a model defect (fix it in a new version and re-run everything) or a wrong expectation (correct the spec and say why). Never weaken an expectation just to make a test pass.
- Each run takes a few seconds to a minute, depending on model size. Run the whole set after any structural change.

## 5. Report
Give the user the table of tests with expected and actual results, every FAIL with its cause and fix, and the base outputs for reference.
