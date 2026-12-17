"""Mechanical audit of an Excel financial model against the CFI-based model standard.

Usage:
    python3 audit_model.py MODEL.xlsx [--out DIR] [--allow 0,1,2,4,12,100,1000,10000]
                           [--calc-sheets Model,Annual] [--skip-colour "Chart Data,Vintages"]

Run it on a RECALCULATED copy (the xlsx skill's recalc.py), so cached values exist.
It never changes the model. It writes audit_report.md and audit_report.json.

Each rule ends PASS, REVIEW (a person must judge) or FAIL (breaks the standard).
The script finds mechanical problems only; the judgement review in
references/audit-checklist.md still has to be done by reading the model.
"""
import argparse, json, os, re, sys
from collections import Counter, defaultdict
from openpyxl import load_workbook
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter

ERRORS = ('#REF!', '#VALUE!', '#DIV/0!', '#NAME?', '#N/A', '#NUM!', '#NULL!')
STD_ORDER = ['Cover', 'Dashboard', 'Charts', 'Drivers', 'Inputs', 'Model']
REF_RE = re.compile(r"(?:'[^']+'|[A-Za-z_][\w\.]*)?!?\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?")
NUM_RE = re.compile(r'(?<![A-Za-z_\d\.])\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')


def rgb(color):
    try:
        if color is None or color.type != 'rgb' or not isinstance(color.rgb, str):
            return None
        return color.rgb[-6:].upper()
    except Exception:
        return None


def hue(h):
    """Classify a font colour as blue, green, black or other."""
    if h is None:
        return 'black'
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if max(r, g, b) < 70:
        return 'black'
    if b >= 140 and b > r + 40 and b > g + 15:
        return 'blue'
    if g >= 90 and g > r + 30 and g > b + 30:
        return 'green'
    return 'other'


def uncached_formulas(path):
    """Formula cells with no stored value at all (never calculated). Read from the sheet XML,
    because openpyxl shows an empty-text result and a missing value both as None."""
    import zipfile
    n = 0
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
                xml = z.read(name).decode('utf-8', 'ignore')
                for attrs, body in re.findall(r'<c ([^>]*)>(.*?)</c>', xml, re.S):
                    if '<f' not in body:
                        continue
                    m = re.search(r'<v>(.*?)</v>', body, re.S)
                    empty = m is None or m.group(1).strip() == ''
                    if empty and 't="str"' not in attrs:      # a calculated empty text is stored as t="str"
                        n += 1
    return n


def other_sheet(formula):
    return '!' in re.sub(r'"[^"]*"', '', formula)


def literals(formula):
    body = re.sub(r'"[^"]*"', '', formula)
    body = REF_RE.sub(' ', body)
    return [m.group(0) for m in NUM_RE.finditer(body)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--out', default='.')
    ap.add_argument('--allow', default='0,1,2,4,12,100,1000,10000')
    ap.add_argument('--calc-sheets', default='Model,Annual')
    ap.add_argument('--skip-colour', default='Chart Data')
    ap.add_argument('--timeline-sheets', default='Model,Inputs,Drivers',
                    help='sheets whose period columns must share one formula per row')
    a = ap.parse_args()
    allow = {float(x) for x in a.allow.split(',') if x}
    calc_sheets = [s.strip() for s in a.calc_sheets.split(',') if s.strip()]
    skip_colour = {s.strip() for s in a.skip_colour.split(',') if s.strip()}
    timeline = {s.strip() for s in a.timeline_sheets.split(',') if s.strip()}

    wf = load_workbook(a.model)                       # formulas
    wv = load_workbook(a.model, data_only=True)       # cached values
    R = []                                            # rules: (id, title, status, detail, locations)

    def rule(rid, title, status, detail, locs=()):
        R.append(dict(id=rid, title=title, status=status, detail=detail, count=len(locs), where=list(locs)[:25]))

    n_form = n_cached = 0
    partial_rows = defaultdict(list)
    errs, red, colour_bad, calc_consts, fills_a = [], [], defaultdict(list), [], []
    vlines, hlines = [], Counter()
    fonts = Counter()
    markers = {}
    incons = []

    for ws in wf.worksheets:
        vs = wv[ws.title]
        markers[ws.title] = sum(1 for c in ws['A'] if c.value == ' ')
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                loc = f"{ws.title}!{c.coordinate}"
                if c.column == 1 and c.fill is not None and c.fill.fill_type not in (None, 'none'):
                    fills_a.append(loc)
                b = c.border
                if b is not None:
                    if (b.left is not None and b.left.style) or (b.right is not None and b.right.style):
                        vlines.append(loc)
                    for side in (b.top, b.bottom):
                        if side is not None and side.style:
                            hlines[side.style] += 1
                if v is None:
                    continue
                if c.font is not None and c.font.name and not (isinstance(v, str) and not v.strip()):
                    fonts[c.font.name] += 1
                if c.number_format and '[red]' in c.number_format.lower():
                    red.append(loc)
                cached = vs[c.coordinate].value
                is_formula = isinstance(v, str) and v.startswith('=')
                if is_formula:
                    n_form += 1
                    if cached is not None:
                        n_cached += 1
                    if isinstance(cached, str) and cached in ERRORS:
                        errs.append(f'{loc} {cached}')
                    for lit in set(literals(v)):
                        try:
                            if float(lit) not in allow:
                                partial_rows[(ws.title, c.row, lit)].append(c.coordinate)
                        except ValueError:
                            pass
                # font colour rule: numbers and numeric formulas only
                if ws.title in skip_colour or isinstance(v, bool):
                    continue
                h = hue(rgb(c.font.color) if c.font is not None else None)
                if isinstance(v, (int, float)):
                    if ws.title in calc_sheets and c.column >= 5:
                        calc_consts.append(f'{loc} = {v}')
                    if h != 'blue':
                        colour_bad['typed number not blue'].append(loc)
                elif is_formula and not isinstance(cached, (str, bool)):
                    want = 'green' if other_sheet(v) else 'black'
                    if h != want:
                        colour_bad[f'formula should be {want}'].append(f'{loc} is {h}')

        # row consistency: every formula in a period row should be the same formula, moved across.
        # Cells are compared after moving each formula to the rightmost cell (moving right never
        # runs off the sheet). A row's exceptions count as documented when one of them, or the
        # row label, carries a comment.
        if ws.title not in timeline:
            continue
        for row in ws.iter_rows(min_col=5):
            cells = [c for c in row if isinstance(c.value, str) and c.value.startswith('=')]
            if len(cells) < 4:
                continue
            anchor = cells[-1]
            forms = []
            for c in cells:
                try:
                    t = Translator(c.value, origin=c.coordinate).translate_formula(anchor.coordinate)
                except Exception:
                    t = c.value
                forms.append((c, t))
            mode, _ = Counter(t for _, t in forms).most_common(1)[0]
            odd = [c for c, t in forms if t != mode]
            first = cells[0]
            documented = any(c.comment is not None for c in odd) or ws.cell(first.row, 2).comment is not None
            if odd and not documented:
                incons.append(f"{ws.title}!row {first.row} ({ws.cell(first.row, 2).value}): " + ', '.join(c.coordinate for c in odd[:8]) + (' …' if len(odd) > 8 else ''))

    # ---------------- rules ----------------
    names = wf.sheetnames
    n_unc = uncached_formulas(a.model)
    rule('R1', 'Recalculated (cached values present)', 'PASS' if n_form and n_unc == 0 else ('FAIL' if n_form else 'REVIEW'),
         (f'{n_form - n_unc} of {n_form} formulas carry a calculated value (cells that calculate to an empty text count as calculated).'
          + (' Recalculate before trusting the other results.' if n_unc else '')) if n_form else 'No formulas found.')
    rule('R2', 'No formula errors', 'PASS' if not errs else 'FAIL', f'{len(errs)} error cells.', errs)
    present = [s for s in STD_ORDER if s in names]
    pos = [names.index(s) for s in present]
    order_ok = pos == sorted(pos) and (not names or names[0] == 'Cover' or 'Cover' not in names)
    rule('R3', 'Sheet order follows the standard (Cover, outputs, drivers, inputs, model)', 'PASS' if order_ok else 'FAIL',
         'Actual order: ' + ' → '.join(names))
    total_col = sum(len(v) for v in colour_bad.values())
    rule('R4', 'Font colours: typed numbers blue, cross-sheet formulas green, other formulas black',
         'PASS' if total_col == 0 else 'FAIL',
         '; '.join(f'{k}: {len(v)}' for k, v in colour_bad.items()) or 'All numbers and numeric formulas follow the rule.',
         [x for v in colour_bad.values() for x in v])
    partial = [f'{sh}!row {r} literal {lit} in {len(cs)} cells ({cs[0]}…) — {wf[sh].cell(r, 2).value}' for (sh, r, lit), cs in sorted(partial_rows.items())]
    rule('R5', 'No numbers typed inside formulas (partial inputs)', 'PASS' if not partial else 'REVIEW',
         f'{len(partial)} rows contain a literal outside the allowed set {sorted(int(x) if x == int(x) else x for x in allow)}. Move real assumptions to blue input cells; unit conversions, look-back windows and lookup arguments can stay if a note says why.', partial)
    rule('R6', 'No typed numbers on calculation sheets', 'PASS' if not calc_consts else 'FAIL',
         f'{len(calc_consts)} typed numbers in period columns of {", ".join(calc_sheets)}.', calc_consts)
    rule('R7', 'Each period row uses one consistent formula', 'PASS' if not incons else 'REVIEW',
         f'{len(incons)} rows on {", ".join(sorted(timeline))} have cells that differ from the row pattern with no comment explaining why.', incons)
    rule('R8', 'Negatives in brackets, no red number formats', 'PASS' if not red else 'FAIL', f'{len(red)} cells use [Red].', red)
    rule('R9', 'Borders: horizontal lines only, boxes only around switches', 'PASS' if len(vlines) <= 12 else 'REVIEW',
         f'Horizontal line styles used: {dict(hlines)}. {len(vlines)} cells have vertical lines; the standard allows them only around switches.', vlines)
    calc_markers = {s: markers.get(s, 0) for s in names if s in ('Model', 'Inputs', 'Drivers')}
    mk_ok = all(v > 0 for v in calc_markers.values()) if calc_markers else False
    rule('R10', 'Column A: no fill; a space marker on every schedule heading', 'PASS' if not fills_a and mk_ok else 'FAIL',
         f'{len(fills_a)} filled cells in column A. Markers per sheet: {markers}.', fills_a)
    main_fonts = [f for f, n in fonts.items() if n > 20]
    rule('R11', 'One font', 'PASS' if len(main_fonts) <= 1 else 'REVIEW', f'Fonts in use (cell count): {dict(fonts.most_common(5))}.')
    dn = len(wf.defined_names)
    vba = a.model.lower().endswith('.xlsm') or getattr(wf, 'vba_archive', None) is not None
    rule('R12', 'No macros and no defined names', 'PASS' if dn == 0 and not vba else 'REVIEW', f'{dn} defined names; macros: {"yes" if vba else "no"}.')
    unfrozen = [ws.title for ws in wf.worksheets if ws.freeze_panes is None and ws.title not in ('Cover', 'Charts', 'Dashboard')]
    rule('R13', 'Title rows frozen on every working sheet', 'PASS' if not unfrozen else 'REVIEW', f'Not frozen: {unfrozen or "none"}.', unfrozen)
    # model checks on the Cover
    chk = None
    if 'Cover' in names:
        cv = wv['Cover']
        for row in cv.iter_rows():
            for c in row:
                if isinstance(c.value, str) and re.search(r'all checks', c.value, re.I):
                    for k in range(1, 6):
                        n = cv.cell(c.row, c.column + k).value
                        if n is not None:
                            chk = (f'Cover!{c.coordinate}', n)
                            break
                if chk:
                    break
            if chk:
                break
    rule('R14', 'Cover shows all model checks passed', 'PASS' if chk and str(chk[1]).strip().lower() in ('yes', 'true', 'ok', '✓') else 'FAIL',
         f'{chk[0]} reads "{chk[1]}".' if chk else 'No "All checks" summary found on a Cover sheet.')

    worst = 'FAIL' if any(r['status'] == 'FAIL' for r in R) else 'REVIEW' if any(r['status'] == 'REVIEW' for r in R) else 'PASS'
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(model=os.path.basename(a.model), overall=worst, formulas=n_form, sheets=names, rules=R),
              open(os.path.join(a.out, 'audit_report.json'), 'w'), indent=1, default=str)
    L = [f'# Model audit: {os.path.basename(a.model)}', '', f'Overall: **{worst}** · {len(names)} sheets · {n_form} formulas', '',
         '| Rule | Check | Result | Detail |', '|---|---|---|---|']
    for r in R:
        L.append(f"| {r['id']} | {r['title']} | {r['status']} | {r['detail'].replace('|', '/')} |")
    for r in R:
        if r['where'] and r['status'] != 'PASS':
            L += ['', f"## {r['id']} {r['title']} — first {len(r['where'])} of {r['count']}", '']
            L += [f'- {w}' for w in r['where']]
    open(os.path.join(a.out, 'audit_report.md'), 'w').write('\n'.join(L) + '\n')
    print(f'overall={worst}')
    for r in R:
        print(f"{r['id']:4} {r['status']:6} {r['title']} — {r['detail'][:150]}")


if __name__ == '__main__':
    main()
