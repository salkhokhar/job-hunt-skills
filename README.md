# Job Hunt Skills

Two skills for Claude that run a job search from start to finish. Claude finds roles, screens them, tailors a resume and cover letter, fills in the application forms and keeps a tracker. You stay in charge of every step that commits you.

## What's here

| Skill | What it does |
|---|---|
| [job-hunt-autopilot](job-hunt-autopilot/SKILL.md) | The process: a first-run interview that builds your profile, the search and screening loop, resume and letter rules, referrals, who does what on a form, and tracking |
| [ats-whisperer](ats-whisperer/SKILL.md) | The mechanics: how to fill Workday, Greenhouse, Ashby, Gem, BambooHR and LinkedIn Easy Apply forms, upload files, and confirm a submission |

Neither skill contains personal details. Everything about you lives in your own files, which the first run creates.

## How it works

1. **First run.** Claude reads your resume and other documents, shows you everything it extracted, and asks you to confirm or correct it. Then it asks about what's missing: target roles, locations, pay floor, work authorization, and how you want to work.
2. **Every run.** Claude searches, removes duplicates, and screens each job against your rules. For the ones that pass, it tailors a resume and letter using only facts you approved, and scores the resume against the posting.
3. **Applying.** Claude fills the form. You sign in, tick the legal boxes, answer the personal questions and click Submit.
4. **Afterwards.** Claude checks the confirmation page, updates the tracker, and looks through the company's other openings.

## What Claude will not do

- Store or type passwords.
- Create accounts or solve CAPTCHAs.
- Tick consent, terms or attestation boxes.
- Answer demographic questions.
- Click Submit.
- Invent anything. Every claim on a resume, letter or form comes from your approved experience bank.

## What you need

One of these setups:

- **Cowork:** the Claude desktop app linked to your computer, with a `Job Applications` folder.
- **Chrome + Drive:** the Claude in Chrome extension for browsing, and the Google Drive connector for files.

## Install

Each folder is one skill: a `SKILL.md` with a name, a description and the instructions. Add both folders to Claude as custom skills. Anthropic's skills documentation has the current steps.

## Status

- The Cowork setup has been used for real applications on the sites listed above.
- The Chrome + Drive setup is written from the documentation and has not been tested yet.
- Job sites change their pages often, so some selectors will go out of date.
- Check each site's terms of use before automating anything on it.
