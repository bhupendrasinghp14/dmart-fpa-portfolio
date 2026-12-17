"""House style for CFI-standard FP&A models built with openpyxl.

Import this in a build script so every model looks and behaves the same:
    import sys; sys.path.insert(0, '<skill>/scripts'); from fpa_style import *

What it gives you
- Colours and number formats (negatives in brackets, zero as a dash, no red).
- put(): writes a cell and colours it by what it is (typed number = blue,
  formula reaching another sheet = green, other formula = black).
- new_sheet(): title rows, frozen panes, print setup, column widths.
- timing(): the flag rows every timeline sheet shares.
- schedule(): a schedule heading with the column-A navigation marker, units
  note and a period header with lines above and below.
- subtotal() / grand_total() / switch_box(): the only borders the standard allows.
- finish(): grouping, column A clean-up and a final colour pass.
Change FONT / SIZE / INPUT once here to apply a different house style.
"""
import re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter, column_index_from_string
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.formatting.rule import FormulaRule, CellIsRule

# ---------------- house style (change here only) ----------------
FONT, SIZE = 'Open Sans', 12
NAVY, HEAD, BAND = '1F3864', '2F5597', 'DCE6F2'
INPUT, LINK, BLACK, GREY = '3271D2', '008000', '000000', '7F7F7F'

AMT = '#,##0_);(#,##0);"–"_)'
AMT1 = '#,##0.0_);(#,##0.0);"–"_)'
AMT2 = '#,##0.00_);(#,##0.00);"–"_)'
PCT = '0.0%_);(0.0%);"–"_)'
PCT2 = '0.00%_);(0.00%);"–"_)'
BPS = '#,##0" bps"_);(#,##0" bps");"–"_)'
CNT = '#,##0_);(#,##0);"–"_)'
DAYS = '0.0" days"_);(0.0" days");"–"_)'
MULT = '0.0"x"_);(0.0"x");"–"_)'

S_THIN = Side('thin', color=BLACK)
S_DOT = Side('dotted', color=BLACK)
S_DBL = Side('double', color=BLACK)
S_HEAD = Side('thin', color=HEAD)

FIRST_PERIOD_COL = 5          # column E: A marker, B label, C units, D spacer
TITLE_ROWS = 3                # rows 1-3 frozen: title, model-check flag, driver status


def fnt(color=BLACK, bold=False, italic=False, size=None):
    return Font(name=FONT, size=size or SIZE, color=color, bold=bold, italic=italic)


def solid(c):
    return PatternFill('solid', fgColor=c)


def col(i):
    """1-based column number -> letter."""
    return get_column_letter(i)


def kind_colour(v):
    """Colour a value by what it is: the CFI font-colour rule."""
    if isinstance(v, bool) or v is None:
        return BLACK
    if isinstance(v, (int, float)):
        return INPUT
    if isinstance(v, str) and v.startswith('='):
        return LINK if refers_other_sheet(v) else BLACK
    return BLACK


def refers_other_sheet(formula):
    body = re.sub(r'"[^"]*"', '', formula)       # ignore text in quotes
    return '!' in body


def put(ws, ref, v, color=None, bold=False, italic=False, size=None, fmt=None, align=None, indent=0):
    """Write a cell. Colour defaults to the CFI rule for the value's kind."""
    c = ws[ref]
    c.value = v
    c.font = fnt(color or kind_colour(v), bold, italic, size)
    if fmt:
        c.number_format = fmt
    if align or indent:
        c.alignment = Alignment(horizontal=align or 'left', vertical='center', indent=indent)
    return c


def label(ws, r, text, unit=None, bold=False, indent=1, italic=False):
    put(ws, f'B{r}', text, bold=bold, italic=italic, indent=indent)
    if unit:
        put(ws, f'C{r}', unit, italic=True, size=SIZE - 2, color=GREY)


def caps(ws, r, text):
    """Section label inside a schedule (upper case, bold)."""
    put(ws, f'B{r}', text.upper(), bold=True)


def new_workbook():
    wb = Workbook()
    wb._named_styles['Normal'].font = Font(name=FONT, size=SIZE)
    wb.remove(wb.active)
    return wb


def new_sheet(wb, name, title, model_name, n_periods=0, check_cell=None, status_formula=None):
    """A sheet with title rows, frozen panes and print setup.
    check_cell: e.g. 'Cover!$I$20' (the "All checks passed" cell) for the row-2 flag.
    status_formula: e.g. '="Drivers Set To: "&Drivers!$E$8' for row 3."""
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 80
    ws.column_dimensions['A'].width = 2.7
    ws.column_dimensions['B'].width = 50
    ws.column_dimensions['C'].width = 14
    ws.column_dimensions['D'].width = 2
    for i in range(n_periods):
        ws.column_dimensions[col(FIRST_PERIOD_COL + i)].width = 12.5
    put(ws, 'B1', title, color=NAVY, bold=True, size=SIZE + 6)
    put(ws, 'B2', model_name, color=GREY, italic=True)
    if check_cell:
        put(ws, 'E2', f'=IF({check_cell}="Yes","✓ Model Checks OK","⚠ Check Model — See Cover")', color=BLACK, bold=True, align='left')
        ws.conditional_formatting.add('E2', FormulaRule(formula=['LEFT($E$2,1)="⚠"'], fill=solid('F4B183'),
                                                        font=Font(name=FONT, bold=True, color='9C0006')))
    if status_formula:
        put(ws, 'E3', status_formula, color=HEAD, bold=True, align='left')
    ws.freeze_panes = f'{col(FIRST_PERIOD_COL)}{TITLE_ROWS + 1}' if n_periods else f'A{TITLE_ROWS + 1}'
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_title_rows = '1:3'
    ws.oddFooter.left.text = model_name.replace('&', '&&') + ' · &A'
    ws.oddFooter.right.text = 'Page &P of &N'
    return ws


def border_row(ws, r, c1, c2, top=None, bottom=None):
    for ci in range(c1, c2 + 1):
        cell = ws.cell(r, ci)
        cell.border = Border(top=top or cell.border.top, bottom=bottom or cell.border.bottom,
                             left=cell.border.left, right=cell.border.right)


def schedule(ws, r, title, last_col, period_header_row=6, note='All figures in ₹ crore unless stated', headers=None, periods=True):
    """Schedule heading: column-A space marker, band, title, units note and a period
    header (linked to the timing row) with a thin line above and below.
    Returns the first free row for the schedule body."""
    ws[f'A{r}'] = ' '                       # Ctrl+Up / Ctrl+Down in column A jumps schedule to schedule
    for ci in range(2, last_col + 1):
        ws.cell(r, ci).fill = solid(BAND)
    put(ws, f'B{r}', title, color=HEAD, bold=True, size=SIZE + 1)
    put(ws, f'B{r + 1}', note, italic=True, size=SIZE - 2)
    if periods:
        for ci in range(FIRST_PERIOD_COL, last_col + 1):
            c = col(ci)
            put(ws, f'{c}{r + 1}', f'={c}${period_header_row}', bold=True, align='right')
        border_row(ws, r + 1, FIRST_PERIOD_COL, last_col, top=S_HEAD, bottom=S_HEAD)
    elif headers:
        for c, h in headers.items():
            put(ws, f'{c}{r + 1}', h, bold=True, align='right')
        first = min(column_index_from_string(c) for c in headers)
        border_row(ws, r + 1, first, last_col, top=S_HEAD, bottom=S_HEAD)
    return r + 3


def subtotal(ws, r, last_col, first_col=FIRST_PERIOD_COL):
    """Dotted line above a subtotal; the row turns bold."""
    border_row(ws, r, first_col, last_col, top=S_DOT)
    _bold_row(ws, r, last_col)


def grand_total(ws, r, last_col, first_col=FIRST_PERIOD_COL):
    """Thin line above and a double line below a grand total."""
    border_row(ws, r, first_col, last_col, top=S_THIN, bottom=S_DBL)
    _bold_row(ws, r, last_col)


def _bold_row(ws, r, last_col):
    for ci in range(2, last_col + 1):
        c = ws.cell(r, ci)
        if c.value is not None:
            f = c.font
            c.font = Font(name=f.name, size=f.size, color=f.color, bold=True, italic=f.italic)


def switch_box(ws, ref):
    """The only box the standard allows: around a switch."""
    ws[ref].border = Border(left=S_THIN, right=S_THIN, top=S_THIN, bottom=S_THIN)


def timing(ws, r0, periods, fy, fq, status_formula, last_col):
    """Timing schedule on a timeline sheet. Rows r0+1..r0+5: period label, fiscal year,
    fiscal quarter, period number, Actual/Forecast status.
    Labels, years and quarters are typed (blue); status is a formula from the as-of switch."""
    ws[f'A{r0}'] = ' '
    for ci in range(2, last_col + 1):
        ws.cell(r0, ci).fill = solid(BAND)
    put(ws, f'B{r0}', 'Timing', color=HEAD, bold=True, size=SIZE + 1)
    names = ['Period', 'Fiscal Year', 'Fiscal Quarter', 'Period Number', 'Period Status']
    for k, t in enumerate(names):
        label(ws, r0 + 1 + k, t)
    for i, p in enumerate(periods):
        c = col(FIRST_PERIOD_COL + i)
        put(ws, f'{c}{r0 + 1}', p, bold=True, align='right')
        put(ws, f'{c}{r0 + 2}', fy[i], align='right')
        put(ws, f'{c}{r0 + 3}', fq[i], fmt='0', align='right')
        put(ws, f'{c}{r0 + 4}', i + 1, fmt='0', align='right')
        put(ws, f'{c}{r0 + 5}', status_formula(c), bold=True, align='right')
    border_row(ws, r0 + 1, FIRST_PERIOD_COL, last_col, top=S_HEAD, bottom=S_HEAD)
    ws.conditional_formatting.add(f'{col(FIRST_PERIOD_COL)}{r0 + 5}:{col(last_col)}{r0 + 5}',
                                  CellIsRule(operator='equal', formula=['"Forecast"'], fill=solid('F2F2F2')))
    return r0 + 7


def timing_link(ws, r0, src_sheet, src_r0, n_periods, status_formula, last_col):
    """Timing rows on every other timeline sheet: links to the one typed timeline
    (single entry), plus its own status row. Same row positions as timing()."""
    ws[f'A{r0}'] = ' '
    for ci in range(2, last_col + 1):
        ws.cell(r0, ci).fill = solid(BAND)
    put(ws, f'B{r0}', 'Timing', color=HEAD, bold=True, size=SIZE + 1)
    names = ['Period', 'Fiscal Year', 'Fiscal Quarter', 'Period Number', 'Period Status']
    for k, t in enumerate(names):
        label(ws, r0 + 1 + k, t)
    for i in range(n_periods):
        c = col(FIRST_PERIOD_COL + i)
        for k in range(4):
            put(ws, f'{c}{r0 + 1 + k}', f"='{src_sheet}'!{c}${src_r0 + 1 + k}", bold=(k == 0), align='right',
                fmt='0' if k >= 2 else None)
        put(ws, f'{c}{r0 + 5}', status_formula(c), bold=True, align='right')
    border_row(ws, r0 + 1, FIRST_PERIOD_COL, last_col, top=S_HEAD, bottom=S_HEAD)
    ws.conditional_formatting.add(f'{col(FIRST_PERIOD_COL)}{r0 + 5}:{col(last_col)}{r0 + 5}',
                                  CellIsRule(operator='equal', formula=['"Forecast"'], fill=solid('F2F2F2')))
    return r0 + 7


def group_schedules(ws):
    """Group the body rows of every schedule (between column-A markers) so the sheet
    collapses to its headings. Summary rows sit above the detail."""
    marks = [c.row for c in ws['A'] if c.value == ' ']
    marks.append(ws.max_row + 2)
    for a, b in zip(marks, marks[1:]):
        if b - 1 > a + 1:
            ws.row_dimensions.group(a + 1, b - 1, outline_level=1, hidden=False)
    ws.sheet_properties.outlinePr.summaryBelow = False


def colour_pass(wb, skip=('Chart Data',)):
    """Re-apply the CFI colour rule to every number and numeric formula. Text cells,
    headers in bold navy/head colour, and Yes/No check formulas keep their colour."""
    fixed = 0
    for ws in wb.worksheets:
        if ws.title in skip:
            continue
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if v is None or isinstance(v, bool):
                    continue
                if isinstance(v, str) and not v.startswith('='):
                    continue
                if isinstance(v, str) and _returns_text(v):
                    continue
                want = kind_colour(v)
                have = (c.font.color.rgb[-6:] if c.font and c.font.color is not None and c.font.color.type == 'rgb' else BLACK)
                if have in (NAVY, HEAD):
                    continue
                if have != want:
                    f = c.font
                    c.font = Font(name=f.name, size=f.size, color=want, bold=f.bold, italic=f.italic)
                    fixed += 1
    return fixed


def _returns_text(formula):
    f = formula.upper()
    return (f.startswith('=IF(') and ('"YES"' in f or '"NO"' in f or '"ACTUAL"' in f or '"✓' in f)) or f.startswith('="')


def finish(wb):
    """Final pass: group schedules, clear any fill in column A, re-apply font colours."""
    for ws in wb.worksheets:
        for c in ws['A']:
            c.fill = PatternFill(fill_type=None)
        if any(c.value == ' ' for c in ws['A']):
            group_schedules(ws)
    return colour_pass(wb)
