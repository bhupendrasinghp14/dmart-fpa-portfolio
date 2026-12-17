"""Worked example for build mode: a complete three-statement quarterly model for a FICTIONAL
company ("Example Retail Ltd"), 12 history quarters + 8 forecast quarters, built with
fpa_style.py to the model standard. Every number is invented; nothing describes a real company.

    python3 build_example_model.py OUT.xlsx

Read it as a pattern, not a template to copy blindly: a real company needs its own drivers
(store network, capacity, subscribers...), its own filing calendar and its own checks.
Layout: Cover → Drivers → Inputs → Model (timing, income statement, working capital,
fixed assets, equity, debt and cash, cash flow statement, balance sheet, checks).
"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from fpa_style import *                                   # noqa: F401,F403
from openpyxl.comments import Comment
from openpyxl.worksheet.datavalidation import DataValidation

OUT = sys.argv[1] if len(sys.argv) > 1 else 'Example_Model.xlsx'
NAME = 'Example Retail Ltd — Quarterly Model (Fictional Data)'

# ---------------- timeline: 12 history + 8 forecast ----------------
H, F = 12, 8
PER, FY, FQ = [], [], []
y, q = 24, 3                                            # first history quarter: Q3 FY24
for _ in range(H + F):
    PER.append(f'Q{q} FY{y}'); FY.append(f'FY{y}'); FQ.append(q)
    q += 1
    if q == 5: q, y = 1, y + 1
N = len(PER)
FC = FIRST_PERIOD_COL
LC = FC + N - 1
C = [col(FC + i) for i in range(N)]                     # period column letters
E = C[0]

# ---------------- fictional history (simulated so every statement ties) ----------------
random.seed(7)
rd = lambda x: round(x, 2)
season = {1: 0.98, 2: 0.95, 3: 1.08, 4: 0.99}
D = {k: [] for k in ['rev', 'cogs', 'opex', 'dep', 'fin', 'oi', 'tax', 'pat',
                     'cash', 'rec', 'inv', 'fa', 'pay', 'bor', 'eq', 'capex']}
cash, fa, bor = 320.0, 6000.0, 450.0
for t in range(H):
    rev = rd(4000 * 1.045 ** t * season[FQ[t]] * random.uniform(0.98, 1.02))
    cogs = rd(rev * random.uniform(0.842, 0.852))
    opex = rd(rev * random.uniform(0.068, 0.072))
    dep = rd(fa * random.uniform(0.024, 0.026))
    fin = rd(bor * 0.08 / 4)
    oi = rd(cash * 0.06 / 4)
    pbt = rev - cogs - opex - dep - fin + oi
    tax = rd(max(pbt, 0) * 0.25)
    pat = rd(pbt - tax)
    inv = rd(cogs * random.uniform(32, 38) / 91.25)
    rec = rd(rev * random.uniform(1.5, 2.5) / 91.25)
    pay = rd(cogs * random.uniform(7, 9) / 91.25)
    capex = rd(random.uniform(260, 340))
    if t == 0:
        eq = rd(cash + rec + inv + fa - pay - bor)       # opening balance sheet balances by construction
    else:
        fa = rd(fa + capex - dep)
        eq = rd(eq + pat)
        dwc = (D['inv'][-1] + D['rec'][-1] - D['pay'][-1]) - (inv + rec - pay)
        pre = cash + pat + dep + dwc - capex
        draw = rd(max(random.uniform(-120, 120), 150 - pre, -bor))
        bor = rd(bor + draw)
        cash = rd(pre + draw)
    for k, v in dict(rev=rev, cogs=cogs, opex=opex, dep=dep, fin=fin, oi=oi, tax=tax, pat=pat, cash=cash, rec=rec,
                     inv=inv, fa=fa, pay=pay, bor=bor, eq=eq, capex=capex).items():
        D[k].append(v)
for t in range(H):
    assert abs(D['cash'][t] + D['rec'][t] + D['inv'][t] + D['fa'][t] - D['pay'][t] - D['bor'][t] - D['eq'][t]) < 0.02

wb = new_workbook()
CHECK = 'Cover!$I$20'
cover = new_sheet(wb, 'Cover', 'Cover', NAME)
DV = new_sheet(wb, 'Drivers', 'Drivers', NAME, N, CHECK, '="Drivers Set To: "&Drivers!$E$15&"   ·   Last Actual: "&INDEX(Drivers!$E$6:$' + col(LC) + '$6,Drivers!$E$16)')
IN = new_sheet(wb, 'Inputs', 'Inputs — Filed Actuals', NAME, N, CHECK)
M = new_sheet(wb, 'Model', 'Model — Schedules And Financial Statements', NAME, N, CHECK,
              '="Drivers Set To: "&Drivers!$E$15')
IN_REV = 15                                               # Inputs row of filed revenue (asserted below)
# Actual only if the quarter is on or before the last-actual switch AND has filed data:
# moving the switch past the data can then never turn an empty quarter into an "actual".
status = lambda c: f'=IF(AND({c}$9<=Drivers!$E$16,ISNUMBER(Inputs!{c}${IN_REV})),"Actual","Forecast")'
A = lambda c: f'{c}$10="Actual"'

# ================= INPUTS (the one typed timeline + filed history) =================
timing(IN, 5, PER, FY, FQ, status, LC)
R = {}
def in_rows(title, items, fmt=AMT2):
    global r
    r = schedule(IN, r, title, LC)
    for key, text in items:
        R['in_' + key] = r; label(IN, r, text)
        for t in range(H):
            put(IN, f'{C[t]}{r}', D[key][t], fmt=fmt)
        r += 1
    r += 1
r = 12
in_rows('Income Statement — Filed', [('rev', 'Revenue'), ('cogs', 'Cost Of Goods Sold'), ('opex', 'Operating Expenses'),
                                      ('dep', 'Depreciation'), ('fin', 'Finance Cost'), ('oi', 'Other Income'),
                                      ('tax', 'Tax Expense'), ('pat', 'Profit After Tax (As Filed)')])
in_rows('Balance Sheet — Filed', [('cash', 'Cash'), ('rec', 'Trade Receivables'), ('inv', 'Inventories'),
                                  ('fa', 'Net Fixed Assets'), ('pay', 'Trade Payables'), ('bor', 'Borrowings'), ('eq', 'Equity')])
in_rows('Cash Flow Items — Filed', [('capex', 'Capital Expenditure')])
put(IN, f'B{r}', 'Source: fictional data generated for the worked example (no real filing).', italic=True, size=SIZE - 2, color=GREY)
r += 2
r = schedule(IN, r, 'Input Checks', LC)
R['in_bal'] = r; label(IN, r, 'Filed Assets Less Liabilities And Equity')
for t in range(N):
    c = C[t]
    put(IN, f'{c}{r}', f'=IF(ISNUMBER({c}{R["in_cash"]}),{c}{R["in_cash"]}+{c}{R["in_rec"]}+{c}{R["in_inv"]}+{c}{R["in_fa"]}-{c}{R["in_pay"]}-{c}{R["in_bor"]}-{c}{R["in_eq"]},0)', fmt=AMT2)
R['in_bal_max'] = r + 1; label(IN, r + 1, 'Largest Absolute Difference', bold=True)
put(IN, f'E{r+1}', f'=MAX(MAX({E}{r}:{C[-1]}{r}),-MIN({E}{r}:{C[-1]}{r}))', fmt=AMT2, bold=True)
assert R['in_rev'] == IN_REV
REPORTED = f'COUNT(Inputs!${E}${R["in_rev"]}:${C[-1]}${R["in_rev"]})'

# ================= DRIVERS =================
timing_link(DV, 5, 'Inputs', 5, N, lambda c: f'=Inputs!{c}$10', LC)
r = schedule(DV, 12, 'Model Switches', LC, periods=False, note='Choose from the drop-down list; blue cells are inputs')
label(DV, 15, 'Scenario Switch'); put(DV, 'E15', 'Base Case', color=INPUT, align='left'); switch_box(DV, 'E15')
dv = DataValidation(type='list', formula1='"Base Case,Upside Case,Downside Case"', allow_blank=False); DV.add_data_validation(dv); dv.add('E15')
label(DV, 16, 'Last Actual Period Number', '(period)'); put(DV, 'E16', H, fmt='0'); switch_box(DV, 'E16')
label(DV, 17, 'Scenario Number', '(helper)'); put(DV, 'E17', '=MATCH($E$15,{"Base Case","Upside Case","Downside Case"},0)', fmt='0')
r = schedule(DV, 19, 'Operating Drivers', LC, periods=False, headers={'E': 'Value'}, note='Single values used in every forecast quarter')
DRV = {}
for key, text, unit, v, fm in [('gm', 'Gross Margin', '(% of revenue)', 0.153, PCT), ('opex', 'Operating Expenses', '(% of revenue)', 0.070, PCT),
                               ('invd', 'Inventory Days', '(days of COGS)', 35, AMT1), ('recd', 'Receivable Days', '(days of revenue)', 2, AMT1),
                               ('payd', 'Payable Days', '(days of COGS)', 8, AMT1), ('diq', 'Days In A Quarter', '(days)', 91.25, AMT2),
                               ('deprate', 'Depreciation Rate', '(% of opening FA per quarter)', 0.025, PCT2), ('capex', 'Capital Expenditure', '(₹ cr per quarter)', 300, AMT),
                               ('rbor', 'Interest Rate On Borrowings', '(% a year)', 0.08, PCT), ('rcash', 'Interest Rate On Cash', '(% a year)', 0.06, PCT),
                               ('tax', 'Tax Rate', '(% of PBT)', 0.25, PCT), ('mincash', 'Minimum Cash Balance', '(₹ cr)', 150, AMT),
                               ('qpy', 'Quarters In A Year', '(count)', 4, '0')]:
    DRV[key] = f'Drivers!$E${r}'; label(DV, r, text, unit); put(DV, f'E{r}', v, fmt=fm); r += 1
r += 1
r = schedule(DV, r, 'Revenue Growth By Scenario (Year On Year)', LC)
G = {}
for k, (case, base) in enumerate([('Base Case', 0.18), ('Upside Case', 0.22), ('Downside Case', 0.13)]):
    G[case] = r; label(DV, r, case, '(% YoY)')
    for t in range(H, N):
        put(DV, f'{C[t]}{r}', base - 0.005 * (t - H), fmt=PCT)
    r += 1
R['g_live'] = r; label(DV, r, 'Live Case (Per Scenario Switch)', '(% YoY)', bold=True)
for t in range(H, N):
    c = C[t]
    put(DV, f'{c}{r}', f'=CHOOSE($E$17,{c}{G["Base Case"]},{c}{G["Upside Case"]},{c}{G["Downside Case"]})', fmt=PCT, bold=True)
subtotal(DV, r, LC)

# ================= MODEL =================
timing_link(M, 5, 'Inputs', 5, N, status, LC)
MR = {}
def mrow(key, text, fn, fmt=AMT, start=0, unit=None, bold=False, indent=1):
    """One model row: the same formula in every period column from `start`."""
    global r
    MR[key] = r; label(M, r, text, unit, bold=bold, indent=indent)
    for t in range(start, N):
        c = C[t]; p = col(FC + t - 1); ly = col(FC + t - 4)
        put(M, f'{c}{r}', fn(c, p, ly), fmt=fmt, bold=bold)
    r += 1
inp = lambda k, c: f'Inputs!{c}${R["in_" + k]}'

r = schedule(M, 12, 'Income Statement', LC)
mrow('rev', 'Revenue', lambda c, p, ly: f'=IF({A(c)},{inp("rev", c)},{ly}{r}*(1+Drivers!{c}${R["g_live"]}))', bold=True)
mrow('cogs', 'Cost Of Goods Sold', lambda c, p, ly: f'=IF({A(c)},{inp("cogs", c)},{c}{MR["rev"]}*(1-{DRV["gm"]}))')
mrow('gp', 'Gross Profit', lambda c, p, ly: f'={c}{MR["rev"]}-{c}{MR["cogs"]}', bold=True); subtotal(M, MR['gp'], LC)
mrow('opex', 'Operating Expenses', lambda c, p, ly: f'=IF({A(c)},{inp("opex", c)},{c}{MR["rev"]}*{DRV["opex"]})')
mrow('ebitda', 'EBITDA', lambda c, p, ly: f'={c}{MR["gp"]}-{c}{MR["opex"]}', bold=True); subtotal(M, MR['ebitda'], LC)
MR['dep'] = r; r += 1
mrow('ebit', 'EBIT', lambda c, p, ly: f'={c}{MR["ebitda"]}-{c}{MR["dep"]}', bold=True); subtotal(M, MR['ebit'], LC)
MR['fin'] = r; r += 1
MR['oi'] = r; r += 1
mrow('pbt', 'Profit Before Tax', lambda c, p, ly: f'={c}{MR["ebit"]}-{c}{MR["fin"]}+{c}{MR["oi"]}', bold=True); subtotal(M, MR['pbt'], LC)
mrow('tax', 'Tax Expense', lambda c, p, ly: f'=IF({A(c)},{inp("tax", c)},MAX({c}{MR["pbt"]},0)*{DRV["tax"]})')
mrow('pat', 'Profit After Tax', lambda c, p, ly: f'={c}{MR["pbt"]}-{c}{MR["tax"]}', bold=True); grand_total(M, MR['pat'], LC)
mrow('pat_chk', 'Check: Model PAT Less Filed PAT (Actual Quarters)', lambda c, p, ly: f'=IF({A(c)},{c}{MR["pat"]}-{inp("pat", c)},0)', AMT2)
r += 1

r = schedule(M, r, 'Working Capital Schedule', LC)
caps(M, r, 'Days'); r += 1
mrow('invd', 'Inventory Days', lambda c, p, ly: f'=IF({A(c)},{inp("inv", c)}/{c}{MR["cogs"]}*{DRV["diq"]},{DRV["invd"]})', AMT1, unit='(days)')
mrow('recd', 'Receivable Days', lambda c, p, ly: f'=IF({A(c)},{inp("rec", c)}/{c}{MR["rev"]}*{DRV["diq"]},{DRV["recd"]})', AMT1, unit='(days)')
mrow('payd', 'Payable Days', lambda c, p, ly: f'=IF({A(c)},{inp("pay", c)}/{c}{MR["cogs"]}*{DRV["diq"]},{DRV["payd"]})', AMT1, unit='(days)')
caps(M, r, 'Balances'); r += 1
mrow('inv', 'Inventories', lambda c, p, ly: f'=IF({A(c)},{inp("inv", c)},{c}{MR["invd"]}*{c}{MR["cogs"]}/{DRV["diq"]})')
mrow('rec', 'Trade Receivables', lambda c, p, ly: f'=IF({A(c)},{inp("rec", c)},{c}{MR["recd"]}*{c}{MR["rev"]}/{DRV["diq"]})')
mrow('pay', 'Trade Payables', lambda c, p, ly: f'=IF({A(c)},{inp("pay", c)},{c}{MR["payd"]}*{c}{MR["cogs"]}/{DRV["diq"]})')
mrow('nwc', 'Net Working Capital', lambda c, p, ly: f'={c}{MR["inv"]}+{c}{MR["rec"]}-{c}{MR["pay"]}', bold=True); subtotal(M, MR['nwc'], LC)
caps(M, r, 'Cash From Working Capital'); r += 1
mrow('dwc', '(Increase) / Decrease In Working Capital', lambda c, p, ly: f'={p}{MR["nwc"]}-{c}{MR["nwc"]}', start=1)
r += 1

r = schedule(M, r, 'Fixed Asset Schedule', LC)
mrow('fa_open', 'Opening Net Fixed Assets', lambda c, p, ly: f'={p}{r + 3}', start=1)
mrow('fa_capex', 'Add: Capital Expenditure', lambda c, p, ly: f'=IF({A(c)},{inp("capex", c)},{DRV["capex"]})', start=1)
mrow('fa_dep', 'Less: Depreciation', lambda c, p, ly: f'=-{c}{MR["dep"]}', start=1)
MR['fa'] = r; label(M, r, 'Closing Net Fixed Assets', bold=True)
put(M, f'{E}{r}', f'={inp("fa", E)}', fmt=AMT, bold=True)
M[f'{E}{r}'].comment = Comment(f'First quarter ({PER[0]}): starting balance linked from the filed balance sheet; later quarters roll forward.', 'Model')
for t in range(1, N):
    c = C[t]; put(M, f'{c}{r}', f'=SUM({c}{MR["fa_open"]}:{c}{MR["fa_dep"]})', fmt=AMT, bold=True)
subtotal(M, r, LC); r += 1
mrow('fa_chk', 'Check: Closing Less Filed (Actual Quarters)', lambda c, p, ly: f'=IF({A(c)},{c}{MR["fa"]}-{inp("fa", c)},0)', AMT2)
r += 1

# income-statement rows that need balances: opening balances only, so no circularity
for key, text, fn in [('dep', 'Depreciation', lambda c, p: f'=IF({A(c)},{inp("dep", c)},{p}{MR["fa"]}*{DRV["deprate"]})'),
                      ('fin', 'Finance Cost', lambda c, p: f'=IF({A(c)},{inp("fin", c)},{p}{{BOR}}*{DRV["rbor"]}/{DRV["qpy"]})'),
                      ('oi', 'Other Income', lambda c, p: f'=IF({A(c)},{inp("oi", c)},{p}{{CASH}}*{DRV["rcash"]}/{DRV["qpy"]})')]:
    label(M, MR[key], text)
    for t in range(N):
        put(M, f'{C[t]}{MR[key]}', fn(C[t], col(FC + t - 1)), fmt=AMT)

r = schedule(M, r, 'Equity Schedule', LC)
mrow('eq_open', 'Opening Equity', lambda c, p, ly: f'={p}{r + 2}', start=1)
mrow('eq_pat', 'Add: Profit After Tax', lambda c, p, ly: f'={c}{MR["pat"]}', start=1)
MR['eq'] = r; label(M, r, 'Closing Equity', bold=True)
put(M, f'{E}{r}', f'={inp("eq", E)}', fmt=AMT, bold=True)
M[f'{E}{r}'].comment = Comment(f'First quarter ({PER[0]}): starting balance linked from the filed balance sheet.', 'Model')
for t in range(1, N):
    c = C[t]; put(M, f'{c}{r}', f'=SUM({c}{MR["eq_open"]}:{c}{MR["eq_pat"]})', fmt=AMT, bold=True)
subtotal(M, r, LC); r += 1
mrow('eq_chk', 'Check: Closing Less Filed (Actual Quarters)', lambda c, p, ly: f'=IF({A(c)},{c}{MR["eq"]}-{inp("eq", c)},0)', AMT2)
r += 1

r = schedule(M, r, 'Debt And Cash Schedule', LC)
caps(M, r, 'Cash Before Financing'); r += 1
mrow('cash_open', 'Opening Cash', lambda c, p, ly: f'={p}{{CASH}}', start=1)
mrow('d_pat', 'Profit After Tax', lambda c, p, ly: f'={c}{MR["pat"]}', start=1)
mrow('d_dep', 'Add: Depreciation', lambda c, p, ly: f'={c}{MR["dep"]}', start=1)
mrow('d_wc', '(Increase) / Decrease In Working Capital', lambda c, p, ly: f'={c}{MR["dwc"]}', start=1)
mrow('d_capex', 'Less: Capital Expenditure', lambda c, p, ly: f'=-{c}{MR["fa_capex"]}', start=1)
mrow('pre', 'Cash Before Financing', lambda c, p, ly: f'=SUM({c}{MR["cash_open"]}:{c}{MR["d_capex"]})', start=1, bold=True); subtotal(M, MR['pre'], LC)
caps(M, r, 'Revolver'); r += 1
mrow('mincash', 'Minimum Cash Balance', lambda c, p, ly: f'={DRV["mincash"]}', start=1)
mrow('bor_open', 'Opening Borrowings', lambda c, p, ly: f'={p}{{BOR}}', start=1)
mrow('draw', 'Borrowing Drawn / (Repaid)', lambda c, p, ly: f'=IF({A(c)},{inp("bor", c)}-{c}{MR["bor_open"]},MAX({c}{MR["mincash"]}-{c}{MR["pre"]},-{c}{MR["bor_open"]}))', start=1)
MR['bor'] = r; label(M, r, 'Closing Borrowings', bold=True)
put(M, f'{E}{r}', f'={inp("bor", E)}', fmt=AMT, bold=True)
M[f'{E}{r}'].comment = Comment(f'First quarter ({PER[0]}): starting balance linked from the filed balance sheet.', 'Model')
for t in range(1, N):
    c = C[t]; put(M, f'{c}{r}', f'={c}{MR["bor_open"]}+{c}{MR["draw"]}', fmt=AMT, bold=True)
r += 1
MR['cash'] = r; label(M, r, 'Closing Cash', bold=True)
put(M, f'{E}{r}', f'={inp("cash", E)}', fmt=AMT, bold=True)
M[f'{E}{r}'].comment = Comment(f'First quarter ({PER[0]}): starting balance linked from the filed balance sheet.', 'Model')
for t in range(1, N):
    c = C[t]; put(M, f'{c}{r}', f'={c}{MR["pre"]}+{c}{MR["draw"]}', fmt=AMT, bold=True)
subtotal(M, r, LC); r += 1
mrow('cash_chk', 'Check: Closing Cash Less Filed (Actual Quarters)', lambda c, p, ly: f'=IF({A(c)},{c}{MR["cash"]}-{inp("cash", c)},0)', AMT2)
r += 1

# fill the {BOR}/{CASH} placeholders now that those rows exist
for ws in (M,):
    for row in ws.iter_rows(min_col=FC):
        for c in row:
            if isinstance(c.value, str) and ('{BOR}' in c.value or '{CASH}' in c.value):
                c.value = c.value.replace('{BOR}', str(MR['bor'])).replace('{CASH}', str(MR['cash']))

r = schedule(M, r, 'Cash Flow Statement', LC, note='All figures in ₹ crore · links to the schedules only')
mrow('cf_pat', 'Profit After Tax', lambda c, p, ly: f'={c}{MR["d_pat"]}', start=1)
mrow('cf_dep', 'Add: Depreciation', lambda c, p, ly: f'={c}{MR["d_dep"]}', start=1)
mrow('cf_wc', '(Increase) / Decrease In Working Capital', lambda c, p, ly: f'={c}{MR["d_wc"]}', start=1)
mrow('cfo', 'Cash From Operating Activities', lambda c, p, ly: f'=SUM({c}{MR["cf_pat"]}:{c}{MR["cf_wc"]})', start=1, bold=True); subtotal(M, MR['cfo'], LC)
mrow('cfi', 'Cash From Investing Activities (Capital Expenditure)', lambda c, p, ly: f'={c}{MR["d_capex"]}', start=1, bold=True)
mrow('cff', 'Cash From Financing Activities (Borrowings)', lambda c, p, ly: f'={c}{MR["draw"]}', start=1, bold=True)
mrow('cf_net', 'Net Change In Cash', lambda c, p, ly: f'={c}{MR["cfo"]}+{c}{MR["cfi"]}+{c}{MR["cff"]}', start=1, bold=True); subtotal(M, MR['cf_net'], LC)
mrow('cf_open', 'Opening Cash', lambda c, p, ly: f'={c}{MR["cash_open"]}', start=1)
mrow('cf_close', 'Closing Cash', lambda c, p, ly: f'={c}{MR["cf_open"]}+{c}{MR["cf_net"]}', start=1, bold=True); grand_total(M, MR['cf_close'], LC)
r += 1

r = schedule(M, r, 'Balance Sheet', LC, note='All figures in ₹ crore · links to the schedules only')
for key, text, src in [('bs_cash', 'Cash', 'cash'), ('bs_rec', 'Trade Receivables', 'rec'), ('bs_inv', 'Inventories', 'inv'), ('bs_fa', 'Net Fixed Assets', 'fa')]:
    mrow(key, text, lambda c, p, ly, s=src: f'={c}{MR[s]}')
mrow('ta', 'Total Assets', lambda c, p, ly: f'=SUM({c}{MR["bs_cash"]}:{c}{MR["bs_fa"]})', bold=True); grand_total(M, MR['ta'], LC)
for key, text, src in [('bs_pay', 'Trade Payables', 'pay'), ('bs_bor', 'Borrowings', 'bor'), ('bs_eq', 'Equity', 'eq')]:
    mrow(key, text, lambda c, p, ly, s=src: f'={c}{MR[s]}')
mrow('tle', 'Total Liabilities And Equity', lambda c, p, ly: f'=SUM({c}{MR["bs_pay"]}:{c}{MR["bs_eq"]})', bold=True); grand_total(M, MR['tle'], LC)
mrow('bs_chk', 'Check: Assets Less Liabilities And Equity', lambda c, p, ly: f'={c}{MR["ta"]}-{c}{MR["tle"]}', AMT2)
mrow('cf_chk', 'Check: Cash Flow Closing Cash Less Balance Sheet Cash', lambda c, p, ly: f'={c}{MR["cf_close"]}-{c}{MR["bs_cash"]}', AMT2, start=1)
r += 1

r = schedule(M, r, 'Check Summary', LC, periods=False, headers={'E': 'Largest'}, note='Largest absolute difference across all quarters (₹ crore)')
SUMM = {}
for key, text in [('pat_chk', 'Model PAT Less Filed PAT'), ('fa_chk', 'Fixed Assets Less Filed'), ('eq_chk', 'Equity Less Filed'),
                  ('cash_chk', 'Cash Less Filed'), ('bs_chk', 'Balance Sheet Difference'), ('cf_chk', 'Cash Flow Less Balance Sheet Cash')]:
    rr = MR[key]
    SUMM[key] = f'Model!$E${r}'; label(M, r, text)
    put(M, f'E{r}', f'=MAX(MAX({E}{rr}:{C[-1]}{rr}),-MIN({E}{rr}:{C[-1]}{rr}))', fmt=AMT2); r += 1

# ================= COVER =================
cover.column_dimensions['H'].width = 52; cover.column_dimensions['I'].width = 14
put(cover, 'B5', 'Contents', color=HEAD, bold=True, size=SIZE + 1)
for k, (s, d) in enumerate([('Drivers', 'Switches, operating drivers, revenue growth by scenario'),
                            ('Inputs', 'The typed timeline and filed history'),
                            ('Model', 'Income statement, schedules, cash flow, balance sheet, checks')]):
    put(cover, f'B{6 + k}', f'{s} — {d}')
put(cover, 'H5', 'Model Checks', color=HEAD, bold=True, size=SIZE + 1)
TOL = 'Cover!$I$23'
checks = [('Filed Balance Sheets Balance?', f'=IF(Inputs!$E${R["in_bal_max"]}<={TOL},"Yes","No")'),
          ('Model Reproduces Filed PAT?', f'=IF({SUMM["pat_chk"]}<={TOL},"Yes","No")'),
          ('Schedules Reproduce Filed Balances?', f'=IF(MAX({SUMM["fa_chk"]},{SUMM["eq_chk"]},{SUMM["cash_chk"]})<={TOL},"Yes","No")'),
          ('Balance Sheet Balances In Every Quarter?', f'=IF({SUMM["bs_chk"]}<={TOL},"Yes","No")'),
          ('Cash Flow Closing Cash Equals Balance Sheet Cash?', f'=IF({SUMM["cf_chk"]}<={TOL},"Yes","No")'),
          ('Last Actual Within Reported Data?', f'=IF(AND(Drivers!$E$16>=1,Drivers!$E$16<={REPORTED}),"Yes","No")')]
for k, (t, f) in enumerate(checks):
    put(cover, f'H{6 + k}', t); put(cover, f'I{6 + k}', f, align='right')
put(cover, 'H20', 'All Checks Passed', bold=True)
put(cover, 'I20', f'=IF(COUNTIF(I6:I{5 + len(checks)},"Yes")=COUNTA(H6:H{5 + len(checks)}),"Yes","No")', bold=True, align='right')
grand_total(cover, 20, 9, 8)
put(cover, 'H23', 'Check Tolerance (₹ Cr)'); put(cover, 'I23', 0.05, fmt=AMT2)
put(cover, 'B12', 'Fictional company and data, made to demonstrate the model standard. Not a real company; no investment view.', italic=True, color=GREY)

n = finish(wb)
wb.save(OUT)
print('saved', OUT, '| colour fixes', n, '| model rows', M.max_row)
