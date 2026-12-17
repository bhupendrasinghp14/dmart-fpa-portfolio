"""Stress-test any Excel model from a JSON spec: copy it, change inputs to fictional values,
recalculate in LibreOffice and check that outputs and model checks move the way they should.

Usage:
    python3 stress_run.py SPEC.json [--recalc PATH/TO/recalc.py] [--out DIR] [--keep]

The model itself is never changed; every test runs on a copy (deleted afterwards unless --keep).

Spec format (see examples/stress_spec_example.json):
{
  "model": "Model_v1.xlsx",
  "outputs": {"pat_q1": "Model!X76", "borrow_q1": "Model!X161"},      # cells to read in every run
  "checks": {"labels": "Cover!H10:H23", "values": "Cover!I10:I23"},  # the model's own check list
  "all_checks": "Cover!I25",                                          # the summary cell
  "tests": [
    {"name": "scen_upside", "expect": "Upside: PAT up, still balances",
     "edits": [["Drivers", "E8", "Upside Case"]],
     "assert": [{"out": "pat_q1", "vs_base": "up"},
                {"all_checks": "Yes"}]},
    {"name": "tamper_revenue", "expect": "Wrong revenue trips the tie check",
     "edits": [["Inputs", "W29", 15000]],
     "assert": [{"check": "Filed Quarters Tie To Their Totals", "equals": "No"}]}
  ]
}

Assertion kinds (all tests also require zero formula errors unless "allow_errors": true):
  {"out": name, "vs_base": "up" | "down" | "same" | "changed", "tol": 0.01}
  {"out": name, "equals": value} / {"out": name, "abs_max": 0.05} / {"out": name, "min": x} / {"out": name, "max": x}
  {"check": label, "equals": "Yes" | "No" | ...}       a named check on the model's check list
  {"all_checks": "Yes" | "No"}
"""
import argparse, glob, json, os, shutil, subprocess, sys, time
from openpyxl import load_workbook


def find_recalc(given):
    if given:
        return given
    env = os.environ.get('XLSX_RECALC')
    if env and os.path.exists(env):
        return env
    pats = [os.path.expanduser('~/.claude/skills/**/xlsx/scripts/recalc.py'), '/root/.claude/skills/**/xlsx/scripts/recalc.py',
            '/mnt/skills/**/xlsx/scripts/recalc.py', os.path.expanduser('~/.claude/plugins/**/xlsx/scripts/recalc.py')]
    for p in pats:
        hits = glob.glob(p, recursive=True)
        if hits:
            return hits[0]
    sys.exit('recalc.py not found: load the xlsx skill and pass --recalc <path to its scripts/recalc.py>')


def cell(wb, ref):
    sh, addr = ref.rsplit('!', 1)
    return wb[sh.strip("'")][addr.replace('$', '')].value


def rng(wb, ref):
    sh, addr = ref.rsplit('!', 1)
    ws = wb[sh.strip("'")]
    return [c.value for row in ws[addr.replace('$', '')] for c in row]


def run_one(spec, model, name, edits, recalc, out):
    p = os.path.join(out, f'{name}.xlsx')
    shutil.copy(model, p)
    wb = load_workbook(p)
    for sh, addr, val in edits:
        wb[sh][addr].value = val
    wb.save(p)
    t0 = time.time()
    r = subprocess.run(['python3', recalc, p, '180'], capture_output=True, text=True)
    try:
        rc = json.loads(r.stdout)
    except Exception:
        rc = {'error': (r.stdout + r.stderr)[-300:]}
    if 'error' in rc:
        return dict(name=name, recalc_error=rc['error']), p
    v = load_workbook(p, data_only=True)
    res = dict(name=name, errors=rc.get('total_errors'), secs=round(time.time() - t0, 1),
               out={k: cell(v, ref) for k, ref in spec.get('outputs', {}).items()})
    if 'checks' in spec:
        labels, vals = rng(v, spec['checks']['labels']), rng(v, spec['checks']['values'])
        res['checks'] = {str(l): x for l, x in zip(labels, vals) if l is not None}
    if 'all_checks' in spec:
        res['all_checks'] = cell(v, spec['all_checks'])
    return res, p


def num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def judge(test, res, base):
    fails = []
    if res.get('recalc_error'):
        return [f"recalc failed: {res['recalc_error']}"]
    if not test.get('allow_errors') and res.get('errors'):
        fails.append(f"{res['errors']} formula errors")
    for a in test.get('assert', []):
        tol = a.get('tol', 0.01)
        if 'out' in a:
            x, b = res['out'].get(a['out']), base['out'].get(a['out'])
            if 'vs_base' in a:
                if num(x) is None or num(b) is None:
                    fails.append(f"{a['out']}: not a number ({x})")
                    continue
                d = x - b
                ok = {'up': d > tol, 'down': d < -tol, 'same': abs(d) <= tol, 'changed': abs(d) > tol}[a['vs_base']]
                if not ok:
                    fails.append(f"{a['out']} expected {a['vs_base']} vs base: {b:,.2f} → {x:,.2f}")
            if 'equals' in a and x != a['equals'] and not (num(x) is not None and num(a['equals']) is not None and abs(x - a['equals']) <= tol):
                fails.append(f"{a['out']} = {x}, expected {a['equals']}")
            if 'abs_max' in a and (num(x) is None or abs(x) > a['abs_max']):
                fails.append(f"|{a['out']}| = {x}, expected ≤ {a['abs_max']}")
            if 'min' in a and (num(x) is None or x < a['min']):
                fails.append(f"{a['out']} = {x}, expected ≥ {a['min']}")
            if 'max' in a and (num(x) is None or x > a['max']):
                fails.append(f"{a['out']} = {x}, expected ≤ {a['max']}")
        elif 'check' in a:
            got = res.get('checks', {}).get(a['check'])
            if got != a['equals']:
                fails.append(f"check '{a['check']}' = {got}, expected {a['equals']}")
        elif 'all_checks' in a:
            if res.get('all_checks') != a['all_checks']:
                fails.append(f"all checks = {res.get('all_checks')}, expected {a['all_checks']}")
    return fails


def fmt(x):
    return f'{x:,.1f}' if num(x) is not None else str(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--recalc')
    ap.add_argument('--out', default='stress_out')
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    model = spec['model'] if os.path.isabs(spec['model']) else os.path.join(os.path.dirname(os.path.abspath(a.spec)), spec['model'])
    recalc = find_recalc(a.recalc)
    os.makedirs(a.out, exist_ok=True)
    base, bp = run_one(spec, model, 'base', [], recalc, a.out)
    base_fails = judge({'assert': spec.get('base_assert', [{'all_checks': 'Yes'}] if 'all_checks' in spec else [])}, base, base)
    rows = [('base', 'Unchanged model: zero errors, all checks pass', base, base_fails)]
    print(f"base {'PASS' if not base_fails else 'FAIL'} {base_fails or ''}", flush=True)
    if not a.keep and os.path.exists(bp):
        os.remove(bp)
    for t in spec['tests']:
        res, p = run_one(spec, model, t['name'], t.get('edits', []), recalc, a.out)
        f = judge(t, res, base)
        rows.append((t['name'], t.get('expect', ''), res, f))
        print(f"{t['name']:28} {'PASS' if not f else 'FAIL'} {'; '.join(f)}", flush=True)
        if not a.keep and os.path.exists(p):
            os.remove(p)
    outs = list(spec.get('outputs', {}))
    passed = sum(1 for *_, f in rows if not f)
    L = [f"# Stress test: {os.path.basename(model)}", '', f"{passed} of {len(rows)} runs behaved as expected.", '',
         '| Test | What should happen | Result | Errors | All checks | ' + ' | '.join(outs) + ' |',
         '|---|---|---|---|---|' + '---|' * len(outs)]
    for name, exp, res, f in rows:
        o = res.get('out', {})
        L.append(f"| {name} | {exp} | {'PASS' if not f else 'FAIL: ' + '; '.join(f)} | {res.get('errors')} | {res.get('all_checks', '')} | "
                 + ' | '.join(fmt(o.get(k)) for k in outs) + ' |')
    failed_checks = {name: [k for k, v in res.get('checks', {}).items() if v not in ('Yes', 'Not Tested')] for name, _, res, _ in rows}
    L += ['', '## Checks reading other than Yes, by run', '']
    L += [f"- {n}: {', '.join(v) if v else 'none'}" for n, v in failed_checks.items()]
    open(os.path.join(a.out, 'stress_report.md'), 'w').write('\n'.join(L) + '\n')
    json.dump([dict(name=n, expect=e, result=r, failures=f) for n, e, r, f in rows], open(os.path.join(a.out, 'stress_results.json'), 'w'), indent=1, default=str)
    print(f'{passed}/{len(rows)} as expected → {a.out}/stress_report.md')
    sys.exit(0 if passed == len(rows) else 1)


if __name__ == '__main__':
    main()
