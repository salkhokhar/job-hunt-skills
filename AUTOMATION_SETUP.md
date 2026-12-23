# Hands-Free Chrome & Project Automation Setup

Follow these steps once so scheduled searches, ATS board sweeps, and form fills run automatically without browser permission popups, idle tab reloads, or manual "Allow" prompts during scheduled jobs.

---

## Step 1: Create the Dedicated `Job Search Chrome` Profile

Separating job-search automation from your daily Chrome avoids Chrome's remote-debugging approval popups and keeps your personal tabs untouched.

### Option A — Auto-launch via script *(Recommended)*

Your agent can launch Chrome automatically whenever it is closed using `scripts/ensure_chrome_cdp.ps1`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\ensure_chrome_cdp.ps1"
```

### Option B — Desktop shortcut (Windows)

1. Right-click Desktop → **New → Shortcut**.
2. Paste as **Location** (replace `<YOUR_USER>`):
   ```text
   "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9223 --user-data-dir="C:\Users\<YOUR_USER>\.cache\chrome-jobsearch"
   ```
3. Name it **`Job Search Chrome`** → **Finish**.

### One-time setup inside `Job Search Chrome`

1. Open **`Job Search Chrome`**.
2. Sign in once to **LinkedIn**, **Blind** (`teamblind.com`), your application **Gmail**, and your **password manager extension** (if you use one).
3. Go to **`chrome://settings/performance`** and turn **Memory Saver → OFF** *(since this profile is only for job search, turning it off protects every ATS tab from discarding unsubmitted forms without adding hundreds of domains)*.

---

## Step 2: Connect `chrome-devtools-mcp`

Add `--browserUrl` (to attach to port `9223`) and `--workspace` (so `upload_file` can read PDFs inside your `Job Applications` folder) to your MCP config, then **fully restart** your AI client:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": [
        "-y",
        "chrome-devtools-mcp@latest",
        "--browserUrl", "http://127.0.0.1:9223",
        "--workspace", "C:\\Path\\To\\JobApplications"
      ]
    }
  }
}
```

---

## Step 3: Set Up Project & Tool Permissions (Zero Scheduled-Run Prompts)

If scheduled runs fail waiting for someone to click **Allow**, add narrow allowlist rules in your AI app settings:

1. **Create / open the Project:**
   - Open **Settings → Projects** → select or add your `JobApplications` folder so skills (`job-hunt-autopilot`, `ats-whisperer`, `humanizer`) stay scoped to that project.
2. **Allow automation tools (`Settings → Agent → Permissions`):**
   - Keep **This computer** on **`Request Review`**, expand **Advanced → Tool permissions → Open**, and under **This Computer**:
     - **Terminal commands → Add (`Allow`):** `powershell`
     - **Terminal commands → Add (`Allow`):** `python`
     - **MCP tools → Add (`Allow`):** `chrome-devtools`
   *(Allowing just those three lets scheduled sweeps launch `ensure_chrome_cdp.ps1`, parse job boards, update Excel trackers, and inspect Chrome tabs unattended while keeping other commands gated.)*

---

## Step 4: Set Up Scheduled Job-Search Automations

Once Steps 1–3 work, create recurring schedules (for example weekday mornings/afternoons and a weekend check) using prompts like this:

```text
1. Run scripts/ensure_chrome_cdp.ps1 if port 9223 is down.
2. Read job-hunt-autopilot/SKILL.md, ats-whisperer/SKILL.md, _tools/Job Search Guide.md, and Job Applications Master Tracker.xlsx.
3. Check Blind notifications (`teamblind.com/notifications`) AND open every active Blind post URL from recent `_runs` drafts to catch new comments or DM offers.
4. Run a junior/intermediate-first LinkedIn + Saved Preferences search plus `scripts/board_sweep.py` for greenhouse/ashby/lever, dedupe against the tracker, and apply the Guide's full filter rules. Never wait on a browser JS loop by ending your turn without a timer — either await bounded chunks inside `evaluate_script` or set a timer (`schedule`) before ending your turn so you wake up and finish.
5. Update `Job Applications Master Tracker.xlsx` (back up first), write `_runs/YYYY-MM-DD job-digest.md`, append `_runs/run-log.md`, and reply with a concise scannable digest.
```

> **Note:** Never instruct an automation to click **Submit**, **Post**, **Send**, enter passwords, or answer Legal/Self-ID boxes. Automations only discover, screen, stage packages, monitor referrals, and prepare hand-offs for your review.
