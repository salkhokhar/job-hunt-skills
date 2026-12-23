#!/usr/bin/env python3
"""Form Fill Checklist: one row per job x section, plus a tick grid per job.

Usage:
  python fillcheck.py --init [--file PATH]       # create an empty checklist workbook
  python fillcheck.py JOB.json [--file PATH]     # add or update one job
  python fillcheck.py --status 42 [--file PATH]  # print what is missing for a job
  python fillcheck.py --all [--file PATH]        # print Ready/Missing for every job

JOB.json schema:
  {"#": 1, "company": "Acme Corp", "role": "AI Engineer", "ats": "Ashby", "tab": "Page 2",
   "items": {"S01": ["ok", "name, email, phone"], "S04": ["na", "no cover letter field"]}}

Status shorthand: ok = done, na = not on form, user = left for the user, x = missing.
Never write self-ID values (gender, race, disability, veteran) here: write "from Standard answers".
"""
import argparse
import datetime
import json
import os
import sys

import openpyxl
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DEFAULT_PATH = os.environ.get("FILLCHECK_PATH") or os.path.join(os.getcwd(), "Form Fill Checklist.xlsx")
PATH = DEFAULT_PATH

SECTIONS = [
    ("S01", "Contact details", "Full name, preferred name, application email, phone (from Standard answers).", "Guide"),
    ("S02", "Location / address", "City, region, country, postal code or street address where asked.", "Standard answers"),
    ("S03", "Resume", "This job's tailored resume PDF is attached (filename verified on the page).", "Job folder"),
    ("S04", "Cover letter", "This job's cover letter PDF is attached, or N/A when the form has no field.", "Job folder"),
    ("S05", "Links", "LinkedIn, GitHub, portfolio/website in every field that takes them.", "Standard answers"),
    ("S06", "Work experience", "Every work entry (with co-op/intern merge rule), titles, dates, locations, descriptions.", "Form entries"),
    ("S07", "Education", "All degrees in order with school, degree, field, dates and location; count verified on page.", "Form entries"),
    ("S08", "Languages", "Languages and proficiency levels matching Standard answers.", "Standard answers"),
    ("S09", "Skills", "Supported skills from this job's resume that exist in the form's skill list.", "Experience Bank"),
    ("S10", "Work authorization", "Authorization status and sponsorship answers matching Standard answers.", "Standard answers"),
    ("S11", "Salary", "Clean rounded figure per Guide salary rules (ATS box/midpoint or Guide default).", "Guide"),
    ("S12", "Notice / start date", "Notice period and earliest start date matching Standard answers.", "Standard answers"),
    ("S13", "Years of experience", "Experience count calculated according to the Guide's counting rules.", "Guide"),
    ("S14", "Written answers", "Job-specific answers from the Experience Bank, humanizer-clean, within char limits.", "Experience Bank"),
    ("S15", "Other screening questions", "Previous employer, how you heard, relatives, legal/relocation screening questions.", "Standard answers"),
    ("S16", "Pronouns / self-ID", "Pronouns and self-ID handled per Standard answers. Never record private values here.", "Standard answers"),
    ("S17", "Optional fields", "Every optional field filled where an answer exists; anything left blank notes why.", "Guide"),
    ("S18", "Left for user", "Sign-in, CAPTCHA, consents, T&Cs, legal acknowledgements, final Submit.", "Hard rules"),
    ("S19", "Final check", "Read-back of every field on the live page: zero missing required fields (except S18); files verified.", "Live read-back"),
    ("S20", "Submitted", "User submitted; confirmation page verified and logged in Master Tracker.", "Tracking"),
]

CODES = [c for c, _, _, _ in SECTIONS]
NAMES = {c: n for c, n, _, _ in SECTIONS}
ST = {"ok": "✓ Done", "na": "N/A", "user": "User", "x": "✗ Missing"}
STATUS_LIST = ["✓ Done", "N/A", "User", "✗ Missing"]

F = Font(name="Arial", size=10)
FB = Font(name="Arial", size=10, bold=True, color="FFFFFF")
FT = Font(name="Arial", size=14, bold=True)
HDR = PatternFill("solid", start_color="305496")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
GREEN = PatternFill("solid", start_color="C6EFCE")
GREY = PatternFill("solid", start_color="E7E6E6")
AMBER = PatternFill("solid", start_color="FFEB9C")
RED = PatternFill("solid", start_color="FFC7CE")

GRID_FIRST = 6
GRID_W = 30
GRID_LAST = GRID_FIRST + len(CODES) - 1
C_MISS, C_READY, C_SUB = GRID_LAST + 1, GRID_LAST + 2, GRID_LAST + 3


def L(col_idx):
    return get_column_letter(col_idx)


def create(path=None):
    target = path or PATH
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    wb = openpyxl.Workbook()
    g = wb.active
    g.title = "By job"
    c = wb.create_sheet("Checklist")
    s = wb.create_sheet("Sections")

    heads = (
        ["#", "Company", "Role", "ATS", "Tab / link"]
        + [f"{code} {NAMES[code]}" for code in CODES]
        + ["Missing (S01-S19)", "Ready for hand-off", "Submitted"]
    )
    for i, h in enumerate(heads, 1):
        g.cell(1, i, h)

    c_heads = [
        "Key", "#", "Company", "Role", "Code", "Section", "Status",
        "What was filled (exact values) / why N/A / what is left",
        "Checked at", "Source", "Shown in By job",
    ]
    for i, h in enumerate(c_heads, 1):
        c.cell(1, i, h)

    s.cell(1, 1, "Form Fill Checklist").font = FT
    notes = [
        "One row per job and section on the Checklist sheet; the By job sheet summarizes one row per job.",
        "Status values: ✓ Done (filled and read back) · N/A (field absent) · User (left for user on purpose) · ✗ Missing.",
        "Each By job cell reflects Checklist status + summary. Blank cells count as missing. Ready for hand-off = YES only when S01-S19 have zero blanks and zero ✗ Missing.",
        "Update this file via scripts/fillcheck.py before every hand-off. Editable cells: Checklist columns G (Status) and H (Notes).",
        'Self-ID values (gender, race, disability, veteran) are never stored here; record "from Standard answers".',
    ]
    for i, note in enumerate(notes, 2):
        s.cell(i, 1, note).font = F

    r0 = len(notes) + 3
    for i, h in enumerate(["Code", "Section", "Done means", "Source"], 1):
        s.cell(r0, i, h)
    for j, row in enumerate(SECTIONS, r0 + 1):
        for i, val in enumerate(row, 1):
            s.cell(j, i, val)

    style(wb)
    wb.save(target)
    return target


def style(wb):
    g, c, s = wb["By job"], wb["Checklist"], wb["Sections"]
    for ws in (g, c, s):
        for row in ws.iter_rows():
            for cell in row:
                if cell.row == 1 and ws is not s:
                    continue
                cell.font = F if not (ws is s and cell.row == 1) else FT
    for ws, hdr_row in ((g, 1), (c, 1)):
        for cell in ws[hdr_row]:
            cell.font = FB
            cell.fill = HDR
            cell.border = BOX
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")

    r0 = 8
    for cell in s[r0]:
        if cell.value:
            cell.font = FB
            cell.fill = HDR
    for row in s.iter_rows(min_row=r0 + 1):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = BOX
    s.column_dimensions["A"].width = 8
    s.column_dimensions["B"].width = 24
    s.column_dimensions["C"].width = 80
    s.column_dimensions["D"].width = 22

    g.row_dimensions[1].height = 58
    for k, v in {1: 6, 2: 20, 3: 36, 4: 18, 5: 14}.items():
        g.column_dimensions[L(k)].width = v
    for col in range(GRID_FIRST, GRID_LAST + 1):
        g.column_dimensions[L(col)].width = GRID_W
    g.column_dimensions[L(C_MISS)].width = 12
    g.column_dimensions[L(C_READY)].width = 14
    g.column_dimensions[L(C_SUB)].width = 12

    texts = {}
    for row in c.iter_rows(min_row=2, values_only=True):
        if row[1] is None:
            continue
        texts.setdefault(row[1], []).append((row[7] or "") + "      ")
    for r in range(2, g.max_row + 1):
        n = g.cell(r, 1).value
        if n is None:
            continue
        lines = max(
            [1] + [sum(max(1, -(-len(part) // int(GRID_W * 1.35))) for part in t.split("\n")) for t in texts.get(n, [])]
        )
        g.row_dimensions[r].height = min(409, max(30, 13 * lines + 6))

    g.freeze_panes = L(GRID_FIRST) + "2"
    for row in g.iter_rows(min_row=2):
        for cell in row:
            cell.border = BOX
            grid = GRID_FIRST <= cell.column <= GRID_LAST
            cell.alignment = Alignment(
                horizontal="left" if (grid or 1 < cell.column < GRID_FIRST) else "center",
                vertical="top",
                wrap_text=grid or cell.column == 3,
            )

    for k, v in {1: 12, 2: 6, 3: 18, 4: 30, 5: 6, 6: 22, 7: 11, 8: 70, 9: 16, 10: 20, 11: 40}.items():
        c.column_dimensions[L(k)].width = v
    c.column_dimensions["A"].hidden = True
    c.freeze_panes = "E2"
    c.auto_filter.ref = f"A1:K{max(c.max_row, 2)}"
    for row in c.iter_rows(min_row=2):
        for cell in row:
            cell.border = BOX
            cell.alignment = Alignment(vertical="top", wrap_text=cell.column in (4, 8, 11))

    for ws, rng, first in (
        (g, f"{L(GRID_FIRST)}2:{L(GRID_LAST)}1000", f"{L(GRID_FIRST)}2"),
        (c, "G2:G5000", "G2"),
    ):
        ws.conditional_formatting = ConditionalFormattingList()
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},1)="✓"'], fill=GREEN))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},3)="N/A"'], fill=GREY))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},4)="User"'], fill=AMBER))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'OR({first}="",LEFT({first},1)="✗")'], fill=RED))

    rr = f"{L(C_READY)}2:{L(C_READY)}1000"
    g.conditional_formatting.add(rr, FormulaRule(formula=[f'{L(C_READY)}2="YES"'], fill=GREEN))
    g.conditional_formatting.add(rr, FormulaRule(formula=[f'LEFT({L(C_READY)}2,2)="NO"'], fill=RED))

    c.data_validations.dataValidation = []
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUS_LIST) + '"', allow_blank=True)
    dv.add("G2:G5000")
    c.add_data_validation(dv)
    wb.calculation.fullCalcOnLoad = True


def grid_row(g, num):
    for r in range(2, g.max_row + 1):
        if g.cell(r, 1).value == num:
            return r
    r = g.max_row + 1
    while r > 2 and g.cell(r - 1, 1).value is None:
        r -= 1
    return r


def apply(job, path=None):
    target = path or PATH
    if not os.path.exists(target):
        create(target)
    wb = openpyxl.load_workbook(target)
    g, c = wb["By job"], wb["Checklist"]
    num = int(job["#"])
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    rows = {}
    for r in range(2, c.max_row + 1):
        if c.cell(r, 2).value == num:
            rows[c.cell(r, 5).value] = r
    nxt = c.max_row + 1
    while nxt > 2 and c.cell(nxt - 1, 2).value is None:
        nxt -= 1

    items = job.get("items", {})
    for code, _, _, src in SECTIONS:
        r = rows.get(code)
        if r is None:
            r = nxt
            nxt += 1
            c.cell(r, 1, f'=B{r}&"|"&E{r}')
            c.cell(r, 2, num)
            c.cell(r, 5, code)
            c.cell(r, 6, NAMES[code])
            c.cell(r, 10, src)
        c.cell(r, 3, job.get("company"))
        c.cell(r, 4, job.get("role"))
        c.cell(
            r,
            11,
            f'=IF(G{r}="","",IF(LEFT(G{r},1)="✓","✓ ",IF(G{r}="N/A","N/A: ",IF(G{r}="User","User: ","✗ ")))&H{r})',
        )
        if code in items:
            st, what = items[code]
            c.cell(r, 7, ST.get(st, st))
            c.cell(r, 8, what)
            c.cell(r, 9, now)

    r = grid_row(g, num)
    vals = [num, job.get("company"), job.get("role"), job.get("ats"), job.get("tab")]
    for i, v in enumerate(vals, 1):
        if v is not None or g.cell(r, i).value is None:
            g.cell(r, i, v)
    for col in range(GRID_FIRST, GRID_LAST + 1):
        h = L(col)
        g.cell(r, col, f'=IFERROR(INDEX(Checklist!$K:$K,MATCH($A{r}&"|"&LEFT({h}$1,3),Checklist!$A:$A,0))&"","")')

    a, b = L(GRID_FIRST), L(GRID_LAST - 1)
    g.cell(r, C_MISS, f'=SUMPRODUCT(--({a}{r}:{b}{r}=""))+COUNTIF({a}{r}:{b}{r},"✗*")')
    g.cell(r, C_READY, f'=IF({L(C_MISS)}{r}=0,"YES","NO: "&{L(C_MISS)}{r}&" missing")')
    g.cell(r, C_SUB, f'=IF(LEFT({L(GRID_LAST)}{r},1)="✓","Yes","Not yet")')

    style(wb)
    wb.save(target)
    report(num, target)


def statuses(path=None):
    target = path or PATH
    wb = openpyxl.load_workbook(target, read_only=True)
    out = {}
    for row in wb["Checklist"].iter_rows(min_row=2, values_only=True):
        if row[1] is None:
            continue
        out.setdefault(row[1], {"company": row[2], "role": row[3], "s": {}})["s"][row[4]] = (row[6] or "", row[7] or "")
    wb.close()
    return out


def report(num=None, path=None):
    data = statuses(path)
    if not data:
        print("(no jobs logged in checklist yet)")
        return
    for n in sorted(data):
        if num is not None and n != num:
            continue
        d = data[n]
        miss = [f"{k} {NAMES[k]}" for k in CODES[:-1] if (d["s"].get(k, ("", ""))[0] == "" or d["s"][k][0].startswith("✗"))]
        user_items = [d["s"][k][1] for k in CODES[:-1] if d["s"].get(k, ("", ""))[0] == "User"]
        sub = d["s"].get("S20", ("", ""))[0]
        print(
            f"#{n} {d['company']} - {d['role']}: Ready={'YES' if not miss else 'NO'}; Submitted={'Yes' if sub.startswith('✓') else 'not yet'}"
            + (f"; MISSING: {', '.join(miss)}" if miss else "")
            + (f"; for User: {' / '.join(user_items)}" if user_items else "")
        )


def main():
    p = argparse.ArgumentParser(description="Manage Form Fill Checklist.xlsx")
    p.add_argument("files", nargs="*", help="JSON job spec files to apply")
    p.add_argument("--file", default=DEFAULT_PATH, help="Path to Form Fill Checklist.xlsx")
    p.add_argument("--init", action="store_true", help="Create or re-style Form Fill Checklist.xlsx")
    p.add_argument("--status", type=int, help="Print status for job #N")
    p.add_argument("--all", action="store_true", help="Print status for all jobs")
    args = p.parse_args()

    global PATH
    PATH = args.file

    if args.init:
        if not os.path.exists(PATH):
            create(PATH)
        else:
            wb = openpyxl.load_workbook(PATH)
            style(wb)
            wb.save(PATH)
        print("ok", PATH)
    elif args.status is not None:
        report(args.status, PATH)
    elif args.all:
        report(None, PATH)
    elif args.files:
        for jp in args.files:
            with open(jp, encoding="utf-8") as fh:
                apply(json.load(fh), PATH)
    else:
        p.print_help()


if __name__ == "__main__":
    main()
