# Job Hunt Skills

An end-to-end AI job-search toolkit: skills, starter scripts, and clean Excel skeletons that find roles, screen them, tailor resumes and cover letters, check for AI tells, fill application forms, track every job, and build interview prep playbooks. You stay in control of every decision that commits you.

## What's Inside

| Path | What it is |
| :--- | :--- |
| [job-hunt-autopilot/](job-hunt-autopilot/SKILL.md) | Workflow skill: first-run profile interview, search & screening, salary rules, referrals, hiring-manager outreach, form hand-off, tracking, and interview prep |
| [ats-whisperer/](ats-whisperer/SKILL.md) | Browser automation skill: filling Workday, Greenhouse, Ashby, Gem, BambooHR, SuccessFactors, iCIMS, Dayforce, LinkedIn Easy Apply/search, and Blind posts |
| [humanizer/](humanizer/SKILL.md) | Prose-editing skill (MIT license) that removes AI writing tells from resumes, cover letters, and answers |
| [AUTOMATION_SETUP.md](AUTOMATION_SETUP.md) | Step-by-step guide for hands-free automation: dedicated CDP Chrome (`9223`), Memory Saver, MCP `--workspace`, Project & Tool allowlists, and scheduled job sweeps |
| [scripts/](scripts/) | Runnable helpers: workbook initializer (`init_workbooks.py`), 20-gate pre-submit checker (`fillcheck.py`), resume/letter DOCX+PDF builder (`build_package.py`), ATS board sweeper (`board_sweep.py`), dedicated Chrome CDP launcher (`ensure_chrome_cdp.ps1`) |
| [templates/](templates/) | Ready-to-copy Excel skeletons (`Job Applications Master Tracker.xlsx`, `Form Fill Checklist.xlsx`), anonymized HTML interview playbook, sample JSON configs, and starter `_tools/` docs |

Zero personal details live in this repository. Everything about you stays in your own local or Drive folder.

---

## Quick Start (Recommended)

### 1. Prerequisites

- **Python 3.10+** with:
  ```bash
  pip install openpyxl python-docx pypdf
  ```
- **LibreOffice** (`soffice` in `PATH`) for automatic DOCX → PDF conversion in `build_package.py` *(optional if you export PDFs manually or pass `--docx-only`)*.
- **Google Chrome** *(or Cowork's built-in browser)* with ATS domains excluded from **Chrome Settings → Performance → Always keep these sites active** so background tabs do not discard unsubmitted forms.

### 2. Initialize Your Workspace & Excel Skeletons

Run one command inside or pointing at your working folder:

```bash
python scripts/init_workbooks.py --target ./JobApplications --with-docs
```

This creates:
- `Job Applications Master Tracker.xlsx` (all 5 tabs styled and ready: `Applications`, `Skipped`, `Standard answers`, `Career pages`, `Referral offers`)
- `Form Fill Checklist.xlsx` (styled 20-gate pre-submit verification grid managed by `scripts/fillcheck.py`)
- Starter templates in `_tools/` (`Job Search Guide.md`, `Experience and Projects Bank.md`, `Form entries.md`, `Accounts register.md`, `templates/interview_playbook.html`) and `_runs/run-log.md`

*(Blank `.xlsx` templates are also committed directly under [templates/](templates/) if you prefer copying them by hand.)*

### 3. Install the Three Skills

Copy or register all three skill folders (`job-hunt-autopilot/`, `ats-whisperer/`, and `humanizer/`) in your agent:

- **Claude Cowork / Claude Desktop:** Add the three folders as custom skills and link your `JobApplications` folder.
- **Claude in Chrome + Google Drive:** Add the skills to Claude, upload the [templates/](templates/) workbooks to a `Job Applications` Drive folder (converting to Google Sheets/Docs if desired).
- **Google Antigravity / Cursor / Claude Code (`chrome-devtools-mcp`):**
  - Follow the full hands-free setup in **[AUTOMATION_SETUP.md](AUTOMATION_SETUP.md)** (dedicated `Job Search Chrome` on port `9223`, Memory Saver off, `--workspace` MCP config, `powershell` / `python` / `chrome-devtools` tool allowlists, and scheduled sweep prompts).

### 4. First Run

Tell your agent: *"Read my skills and run the first-run setup on my JobApplications folder."* It will inspect your existing resume, ask you to verify extracted dates/claims, interview you in rounds to populate your Guide and Bank, and create blank private Self-ID rows in `Standard answers` for you to fill locally.

---

## Safety & Ownership Boundaries

Your AI agent will **never**:
- Store or enter passwords, OTP codes, or security answers
- Create accounts or solve CAPTCHAs
- Tick legal consent, terms, or attestation boxes
- Answer private demographic / Self-ID questions on your behalf without your stored preference
- Click **Submit**, **Post**, or **Send**
- Invent metrics, tools, dates, or claims outside your approved Experience Bank

---

## Recent Updates (Late December 2026)

- Bundled **`humanizer`** skill (`SKILL.md` + MIT `LICENSE`) directly in the repo.
- Added **`scripts/init_workbooks.py`**, **`scripts/fillcheck.py`** (`S01–S20` verification gate), generic config-driven **`scripts/build_package.py`** (with built-in banned-term & humanizer linter), **`scripts/board_sweep.py`**, and **`scripts/ensure_chrome_cdp.ps1`**.
- Committed ready-to-use Excel templates (`Job Applications Master Tracker.xlsx` & `Form Fill Checklist.xlsx`), anonymized HTML interview playbook, sample JSON configs, and starter `_tools/` Markdown files under **`templates/`**.
- Added **`chrome-devtools-mcp`** setup instructions, **Ashby post-autofill read-back checks**, **Blind `@Company` collision verification**, and **scannable visual digest formatting**.
- Check each site's terms of use before automating anything on it.
