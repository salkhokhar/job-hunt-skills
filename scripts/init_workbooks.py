#!/usr/bin/env python3
"""Initialize a clean Job Applications workspace:
  - Job Applications Master Tracker.xlsx (5 styled tabs + Standard answers skeleton)
  - Form Fill Checklist.xlsx (via scripts/fillcheck.py)
  - Optional starter _tools/*.md docs and _runs/run-log.md (--with-docs)

Usage:
  python scripts/init_workbooks.py --target ./JobApplications --with-docs
"""
import argparse
import os
import shutil
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)
import fillcheck  # noqa: E402

FONT_BODY = Font(name="Arial", size=10)
FONT_HDR = Font(name="Arial", size=10, bold=True, color="FFFFFF")
FILL_HDR = PatternFill("solid", start_color="305496")
FILL_MUTED = PatternFill("solid", start_color="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

APPLICATIONS_HEADERS = [
    ("#", 6),
    ("Company", 20),
    ("Role", 34),
    ("Location", 22),
    ("Salary", 22),
    ("Posted", 18),
    ("Fit", 10),
    ("Apply via", 16),
    ("LinkedIn URL", 32),
    ("Apply URL", 36),
    ("Folder", 28),
    ("Referral status", 24),
    ("Referral contact / notes", 30),
    ("Referral asked on", 16),
    ("Application status", 26),
    ("Applied on", 14),
    ("Account needed / created", 26),
    ("Notes", 48),
    ("Job ID", 18),
]

SKIPPED_HEADERS = [
    ("Company", 24),
    ("Role", 36),
    ("Job ID", 22),
    ("Reason", 60),
]

STANDARD_ANSWER_ROWS = [
    ("Full name", "<First Last>"),
    ("Preferred name", "<First>"),
    ("Email", "<your-application-email@example.com>"),
    ("Phone", "<+1 XXX-XXX-XXXX>"),
    ("Current city / region / country", "<City, Region, Country>"),
    ("Street address (when required)", "<Street, City, Postal/ZIP>"),
    ("Legally authorized to work?", "<Yes / No + status>"),
    ("Require sponsorship now or in future?", "<Yes / No>"),
    ("Work permit / visa note", "<Type & expiry if applicable, else N/A>"),
    ("Willing to relocate?", "<Yes / No + target cities>"),
    ("Salary expectation", "<Clean rounded figure + currency>"),
    ("Notice period / earliest start", "<2 weeks / immediate>"),
    ("Highest education", "<Degree, Field>"),
    ("LinkedIn", "<https://www.linkedin.com/in/handle/>"),
    ("GitHub", "<https://github.com/handle>"),
    ("Portfolio / Website", "<https://yoursite.example>"),
    ("Languages & proficiency", "<English - Native/Fluent, ...>"),
    ("Worked at company before / relatives", "<No (fill per company if applicable)>"),
    ("Self-ID: Gender (user fills privately)", "<User fills directly - never write to AI chat>"),
    ("Self-ID: Race / Ethnicity (user fills privately)", "<User fills directly - never write to AI chat>"),
    ("Self-ID: Disability (user fills privately)", "<User fills directly - never write to AI chat>"),
    ("Self-ID: Veteran status (user fills privately)", "<User fills directly - never write to AI chat>"),
    ("Self-ID: LGBTQ+ / orientation (user fills privately)", "<User fills directly - never write to AI chat>"),
]

CAREER_PAGES_HEADERS = [
    ("Company", 22),
    ("Careers home", 36),
    ("ATS", 16),
    ("Search query 1", 34),
    ("Search query 2", 34),
    ("Location filter", 18),
    ("Link check", 16),
    ("In tracker (#)", 16),
    ("Notes", 34),
    ("Added", 14),
]

REFERRAL_OFFERS_HEADERS = [
    ("Company", 20),
    ("Contact", 22),
    ("Where they offered", 24),
    ("What they said", 32),
    ("Offered on", 14),
    ("Status", 20),
    ("Roles to ask", 28),
    ("Already applied (#)", 18),
    ("DM draft", 38),
    ("Next step", 26),
    ("Resume to send", 26),
]

APPLICATION_STATUSES = [
    "New",
    "Package ready",
    "Held for referral",
    "Filled - waiting for user",
    "Submitted",
    "Yellow - awaiting user",
    "Interviewing",
    "Rejected",
    "Closed",
    "Skipped",
]


def _style_sheet(ws, headers, freeze_cell="B2"):
    for col_idx, (title, width) in enumerate(headers, 1):
        cell = ws.cell(1, col_idx, title)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.row_dimensions[1].height = 28
    ws.freeze_panes = freeze_cell
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(ws.max_row, 2)}"


def create_master_tracker(path, force=False):
    if os.path.exists(path) and not force:
        raise FileExistsError(f"Already exists (use --force to overwrite): {path}")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    wb = openpyxl.Workbook()

    # 1. Applications
    ws_app = wb.active
    ws_app.title = "Applications"
    _style_sheet(ws_app, APPLICATIONS_HEADERS, freeze_cell="C2")
    dv_status = DataValidation(type="list", formula1='"' + ",".join(APPLICATION_STATUSES) + '"', allow_blank=True)
    dv_status.add("O2:O2000")
    ws_app.add_data_validation(dv_status)

    # 2. Skipped
    ws_skip = wb.create_sheet("Skipped")
    _style_sheet(ws_skip, SKIPPED_HEADERS, freeze_cell="A2")

    # 3. Standard answers
    ws_std = wb.create_sheet("Standard answers")
    _style_sheet(ws_std, [("Question", 44), ("Answer", 64)], freeze_cell="A2")
    for r_idx, (q, a) in enumerate(STANDARD_ANSWER_ROWS, 2):
        c1 = ws_std.cell(r_idx, 1, q)
        c2 = ws_std.cell(r_idx, 2, a)
        for c in (c1, c2):
            c.font = FONT_BODY
            c.border = BORDER
            c.alignment = Alignment(vertical="top", wrap_text=True)
        if q.startswith("Self-ID:"):
            c1.fill = FILL_MUTED
            c2.fill = FILL_MUTED

    # 4. Career pages
    ws_cp = wb.create_sheet("Career pages")
    _style_sheet(ws_cp, CAREER_PAGES_HEADERS, freeze_cell="B2")

    # 5. Referral offers
    ws_ref = wb.create_sheet("Referral offers")
    _style_sheet(ws_ref, REFERRAL_OFFERS_HEADERS, freeze_cell="B2")

    wb.save(path)
    return path


def copy_starter_docs(target_dir, force=False):
    docs_src = os.path.join(REPO_ROOT, "templates", "docs")
    tools_dir = os.path.join(target_dir, "_tools")
    runs_dir = os.path.join(target_dir, "_runs")
    os.makedirs(tools_dir, exist_ok=True)
    os.makedirs(runs_dir, exist_ok=True)

    copied = []
    if os.path.isdir(docs_src):
        for fname in os.listdir(docs_src):
            src = os.path.join(docs_src, fname)
            dst = os.path.join(tools_dir, fname)
            if force or not os.path.exists(dst):
                shutil.copy2(src, dst)
                copied.append(dst)

    tpl_html = os.path.join(REPO_ROOT, "templates", "interview_playbook.html")
    dst_tpl_dir = os.path.join(tools_dir, "templates")
    if os.path.isfile(tpl_html):
        os.makedirs(dst_tpl_dir, exist_ok=True)
        dst_html = os.path.join(dst_tpl_dir, "interview_playbook.html")
        if force or not os.path.exists(dst_html):
            shutil.copy2(tpl_html, dst_html)
            copied.append(dst_html)

    run_log = os.path.join(runs_dir, "run-log.md")
    if force or not os.path.exists(run_log):
        with open(run_log, "w", encoding="utf-8") as fh:
            fh.write("# Job Search Run Log\n\nNext row: `#1` · Next change set: `e001`\n")
        copied.append(run_log)
    return copied


def main():
    p = argparse.ArgumentParser(description="Initialize Job Applications Master Tracker & Form Fill Checklist")
    p.add_argument("--target", default=".", help="Target Job Applications folder")
    p.add_argument("--with-docs", action="store_true", help="Also copy starter _tools/*.md docs and templates")
    p.add_argument("--force", action="store_true", help="Overwrite existing files")
    args = p.parse_args()

    target = os.path.abspath(args.target)
    os.makedirs(target, exist_ok=True)

    tracker_path = os.path.join(target, "Job Applications Master Tracker.xlsx")
    checklist_path = os.path.join(target, "Form Fill Checklist.xlsx")

    if not os.path.exists(tracker_path) or args.force:
        create_master_tracker(tracker_path, force=args.force)
        print("created:", tracker_path)
    else:
        print("exists (skipped):", tracker_path)

    if not os.path.exists(checklist_path) or args.force:
        fillcheck.create(checklist_path)
        print("created:", checklist_path)
    else:
        print("exists (skipped):", checklist_path)

    if args.with_docs:
        for path in copy_starter_docs(target, force=args.force):
            print("copied:", path)


if __name__ == "__main__":
    main()
