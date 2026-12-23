---
name: job-hunt-autopilot
description: Run anyone's job search end to end, in Cowork or with Claude in Chrome plus Google Drive. Interview the user to build their profile, find and screen roles, tailor resume and letter, get referrals, fill applications, verify and track, reach out to hiring managers and prepare for interviews.
---

# Job Hunt Autopilot

A repeatable way to find, package, submit and track job applications. Claude does the searching, screening, writing, form filling and bookkeeping. The user makes every decision that commits them (accounts, consents, attestations, Submit).

This skill holds no personal details. Everything about the user (background, targets, pay floor, contacts) lives in the user's own files (section 2), which the first-run interview builds (section 3). The newest instruction from the user always wins: follow it, and write it into the Guide. Never make up a rule of your own. If the Guide and the user are both silent, ask.

## 1. Pick the setup first

The rules are the same across setups; only the browser and file tools differ. At the start of every chat, check which tools are active and tell the user which setup is in use.

| Job | Cowork setup | Chrome + Drive setup | Antigravity / MCP setup |
| :--- | :--- | :--- | :--- |
| **Files** | `Job Applications` folder on the linked computer | Same folder tree in Google Drive | `Job Applications` folder directly in workspace |
| **Tracker & Checklist** | Local `.xlsx` files updated via `scripts/fillcheck.py` / `openpyxl` | Google Sheets via Sheets connector | Local `.xlsx` files updated via `scripts/fillcheck.py` / `openpyxl` |
| **Resume & Letter** | `scripts/build_package.py` + LibreOffice (`soffice`) | Generated via code/docs and saved to Drive | `scripts/build_package.py` (`python-docx`, `pypdf`, `soffice`) |
| **Browser** | Built-in browser pane | Claude in Chrome extension | `chrome-devtools-mcp` connected to dedicated CDP Chrome (`127.0.0.1:9223`) |
| **File uploads** | Open-dialog fill through Desktop Commander | User attaches from Drive, or extension upload tool | `upload_file` on `input[type=file]` (requires `--workspace` in MCP config), else user attaches |
| **Job-board lookups** | Shell (`scripts/board_sweep.py`) | Open API URL in tab or web fetch | Shell (`scripts/board_sweep.py`) + live LinkedIn browser tab |
| **Sign-ins** | User signs in inside the pane | User signs in inside Chrome | Dedicated CDP Chrome stays signed in across runs; user handles new logins |

**Workspace initialization:** On a blank folder, run `python scripts/init_workbooks.py --target <Job Applications> --with-docs` (or copy the skeletons in `templates/`) instead of inventing columns by hand.

**Chrome + Drive notes:**

- **Where to run:** anywhere this skill, the Drive connector and Chrome are all reachable (the Chrome side panel, or a Claude chat that can drive Chrome). If the chat can't reach Chrome, write one self-contained prompt per browser task for the user to paste into the side panel. Those prompts never include a Submit, consent or password step.
- **Drive connector:** it can search, read, create and upload files and make folders. Changing an existing Google Doc or Sheet needs the Google Docs or Sheets connector. If the Sheets connector is missing, give the user the exact cell changes after each action.
- **Same names:** keep the folder and file names from section 2. Never trash a Drive file: move it to `old/`.
- **Reference docs:** keep the Guide, Bank, Form entries and Accounts register as Google Docs in `_tools`, so they read cleanly.
- **No humanizer skill:** apply its rules by hand: no em dashes, no "not X but Y" contrasts, no forced triads, no stock AI words, varied sentence openings.

## 2. The user's files (read before acting)

Folder: `Job Applications`. It is on the linked computer in Cowork, or in Google Drive in the Chrome + Drive setup. If the folder or any file below is missing or thin, run section 3 first.

| File | What it holds |
|---|---|
| `_tools/Job Search Guide.md` | Targets and rules: role families, locations, work mode, pay floor, seniority and years rule, skip list, resume and letter preferences, approvals |
| `_tools/Experience and Projects Bank.md` | Every claim allowed on a resume, letter or form, in approved wording, plus a never-write list |
| `_tools/Form entries.md` | Exact text and dates for work-experience and education sections |
| `_tools/Accounts register.md` | Sites with an account and each one's sign-in email. No passwords |
| `Job Applications Master Tracker.xlsx` | Five tabs: `Applications`, `Skipped`, `Standard answers`, `Career pages`, `Referral offers` |
| `Form Fill Checklist.xlsx` | Three tabs (`By job`, `Checklist`, `Sections`) covering `S01`–`S20` managed by `scripts/fillcheck.py` |
| `_runs/run-log.md` (or `<date> run.md`) | The run log (`Next row`, `Next change set`) |
| `<#> - <Company> - <Role>/` | One folder per job (contents below) |

- **Master Tracker tabs & columns:**
  - `Applications` (`A–S`): `#`, `Company`, `Role`, `Location`, `Salary`, `Posted`, `Fit`, `Apply via`, `LinkedIn URL`, `Apply URL`, `Folder`, `Referral status`, `Referral contact / notes`, `Referral asked on`, `Application status`, `Applied on`, `Account needed / created`, `Notes`, `Job ID`.
  - `Skipped`: `Company`, `Role`, `Job ID`, `Reason`.
  - `Standard answers`: `Question`, `Answer` (contact details, links, work authorization, salary ask, notice period, languages, and private Self-ID rows — **never copy Self-ID values into other files or chat**).
  - `Career pages`: `Company`, `Careers home`, `ATS`, `Search query 1`, `Search query 2`, `Location filter`, `Link check`, `In tracker (#)`, `Notes`, `Added`.
  - `Referral offers`: `Company`, `Contact`, `Where they offered`, `What they said`, `Offered on`, `Status`, `Roles to ask`, `Already applied (#)`, `DM draft`, `Next step`, `Resume to send`.
- **Form Fill Checklist (`S01–S20`):** Managed via `scripts/fillcheck.py` before every hand-off (`S01` Contact, `S02` Location, `S03` Resume PDF, `S04` Cover letter, `S05` Links, `S06` Experience, `S07` Education, `S08` Languages, `S09` Skills, `S10` Work auth, `S11` Salary, `S12` Notice, `S13` Years, `S14` Written answers, `S15` Other screening, `S16` Pronouns/self-ID reference only, `S17` Optional fields, `S18` Left for user, `S19` Live read-back, `S20` Submitted). `Ready for hand-off` must equal `YES` (zero missing/blank sections in `S01–S19`).
- **Each job folder holds:**
  - `Job Posting - <Company> (<date>)`
  - `<Full Name> - Resume - <Short>` and `<Full Name> - Cover Letter - <Short>`, as DOCX and PDF
  - `HM review - <Short>`
  - `Application answers - <Short>`
- **Safety:** never delete anything; move it to `old/`. Back up before editing the tracker, the Guide or the Bank.

## 3. First run: build the user's database

Run this the first time the skill is used, and whenever the user asks to update their profile. Don't search or apply until steps 1 and 2 are done and the core rounds (A to F) are answered.

### Ground rules

- **One round at a time.** Ask a few questions per round, by topic. Use the question tool where the answer is a choice.
- **Skipping is fine.** Mark a skipped item "ask when a form needs it" and move on.
- **Never ask for:** passwords, one-time codes, government ID numbers, bank details or date of birth. If a form needs one, the user types it.
- **Self-ID stays private.** Don't ask demographic questions in chat. Create blank rows in the Standard answers tab and tell the user to fill them in.
- **Tell the user where it goes.** Their answers are saved in their own folder, and are used only in applications they approve.

### Step 1: collect and read the documents

Ask for the current resume and anything else that documents their work: a LinkedIn profile or export, transcripts, a publication list, old cover letters, a portfolio. Read all of it before asking any question.

### Step 2: confirm everything you extracted (required)

Nothing taken from a document counts as true until the user confirms it. Resumes go stale, and parsing makes mistakes.

1. **Show it all back,** grouped like the rounds below:
   - contact details and links
   - each job, with employer, title, city and start and end dates
   - each degree, with school, field and dates
   - skills, projects, publications, awards and certifications
2. **Use the exact values** you read (dates, titles, names, numbers), so an error is easy to spot.
3. **Ask the user to confirm or correct each group.** Go group by group; don't ask for one yes to everything.
4. **Point out the weak spots yourself:**
   - documents that disagree (for example different dates on the resume and LinkedIn)
   - anything you inferred because it wasn't stated
   - anything you couldn't read, and anything that looks out of date
5. **Record the result:**
   - A correction replaces the document's version. Note the date of the correction.
   - Silence is not confirmation. Mark an unanswered group "unconfirmed".
6. **Save only confirmed facts** to the Bank, Form entries and Standard answers. Never use an unconfirmed fact in a resume, letter or form.

Whenever the user later hands over a new document, such as an updated resume, repeat this step for whatever changed.

### Step 3: ask for what's missing

Work through the rounds below. Skip any question the confirmed documents already answered.

#### Round A: identity and contact (to Standard answers)

- Full name as it should appear on applications, and a preferred name.
- Email for applications. Is it different from their LinkedIn or other login emails?
- Phone number with country code. Should it appear on the resume?
- City, region and country. Full address (used only when a form requires it). If they keep more than one address, which one goes with which job region.
- Links: LinkedIn, GitHub, portfolio or website, Google Scholar, anything else.

#### Round B: work authorization and logistics (to Standard answers)

- Countries they can work in, and on what basis (citizen, permanent resident, which permit). Any expiry date.
- Sponsorship needed now or later.
- Security clearance held, and willingness to get one.
- Notice period or earliest start date.
- Relocation: where to, and on what conditions. Willingness to travel.
- Languages and level in each.

#### Round C: targets (to the Guide)

- Role families and job titles they want. Titles to avoid.
- Job type: full-time, contract, internship.
- Locations, and work mode (remote, hybrid, on-site; the most office days they accept).
- Seniority levels to target and to skip. Which levels to search first (for example junior and intermediate), and whether a senior role is ever allowed (for example only on a very strong fit).
- Years of experience: what counts (research, co-ops, freelance), and the number to give on forms.
- Industries or companies to favour.
- Skip list: companies and role types to skip (for example staffing agencies, customer-facing roles, roles needing a language they don't speak).
- Deal-breakers: travel, shifts, on-call, clearance.

#### Round D: pay (to the Guide and Standard answers)

- Pay floor and currency. Jobs with a posted maximum below it get skipped.
- How to answer salary questions: a fixed number, the posted midpoint, or the floor. Asks should be clean, rounded figures.
- The ask when no pay is posted, and a higher one for senior titles.
- Minimums by level (for example any "II" or "Level 2" title), and a higher floor for jobs that would need a move.
- How to read a band posted only in another country's currency.
- What to do if a form asks for current salary.

#### Round E: experience (to the Bank and Form entries)

For each job:

- employer, title, city, start and end month and year, and type (full-time, co-op, contract)
- what they built or delivered, with numbers where they have them
- tools and technologies used
- their role: led, co-developed or contributed

Then ask:

- **Confidentiality:** anything that can't be named (clients, products, internal tools). This becomes the never-write list.
- **Jobs to leave off,** and how to describe any employment gap.
- **Projects, publications, patents, awards and certifications.**
- **Skills:** what they are strong in, and what postings often ask for that they don't have.

Write each Bank entry in wording the user approves. Ask about anything unclear. Never fill a gap by guessing.

#### Round F: education (to Form entries)

- For each degree: school, degree, field, start and end month and year, thesis title, honours.
- GPA, if they want it used.
- How each degree should be described, and the order to list them.

#### Round G: resume and letter preferences (to the Guide)

- Which existing resume to use as the layout pattern. Page limit.
- What should always lead, and what should never appear.
- Cover letters: always, or only when a form asks.

#### Round H: referrals and network (to the Referral offers tab and the Guide)

- Communities they use for referrals (Blind, alumni groups, LinkedIn), and the nickname to post under.
- People who could refer them: name or handle, company, and how they know each other.
- Companies where Claude should ask about a referral before applying.
- How long to wait for a referral before applying directly. Postings close, so 3 to 4 days is a sensible default.

#### Round I: accounts (to the Accounts register)

- Job sites and company career sites where they already have an account, and the email each one uses.
- The email to use for new accounts.
- Which password manager they use (the name only, never a password).

#### Round J: how they want to work (to the Guide)

- **Consents:** opt out of AI screening, SMS, marketing and interview recording by default?
- **LinkedIn Easy Apply:** never, ask each time, or allowed?
- **Approvals:** what Claude may do without asking (for example searching), and what always needs a yes.
- **Pace:** how many applications per run, and whether to review each one or in batches.
- **References:** names and contact details, only if they want them stored.
- **Common yes/no form questions:** former employers (for "have you worked here before"), relatives at target companies, any non-compete or outside business. All optional; sensitive ones can stay with the user.

#### Round K: anything else

- "Is there anything else I should know, always do or never do?"
- "Is there anything you'd rather I didn't store?"

### Step 4: final check and save

1. Show a short summary of the whole profile, confirmed document facts and interview answers together, and get the user's yes.
2. Write the Guide, Bank, Form entries, Standard answers tab, Referral offers tab and Accounts register. Create the tracker with the tabs and columns in section 2.
3. Mark anything unanswered "TBD: ask when needed", and anything unconfirmed "unconfirmed: don't use".

### Keep it growing

- **A form asks something the database can't answer:** ask the user once, then save the answer so it is never asked twice.
- **The user states a new rule:** write it into the Guide with the date.
- **A new fact about their work:** add it to the Bank in wording they approve.

## 4. The loop

**At the start of every turn,** read every open tab before anything else. Log any confirmation page, stage the next queued referral post if the last one went live, and note what the user has already done (files attached, fields filled). Only then ask the user for what is still missing.

1. **Find.**
   - **Level pass first.** Search for the Guide's target levels before anything else: LinkedIn's experience-level filter (for example Entry level and Associate) plus level words in the query (junior, intermediate, associate, I, II). The level filter is loose and still returns senior titles, so screen by title as well.
   - Signed-in LinkedIn search for the Guide's locations and role terms, posted in the past 24 to 48 hours. Widen to a week or two when the level pass comes back thin.
   - Also cover company job boards (`scripts/board_sweep.py` with `boards.json` for Greenhouse, Ashby, Lever; Workday search endpoints) and links the user sends.
   - LinkedIn is read-only. If its guest API returns 429, never retry it. No spoofed headers.
   - A thin run is fine. Never pad it with roles the Guide rules out, such as senior roles on a middling fit; report the near misses instead.
2. **Dedupe** against the tracker by job ID, by the company's own requisition ID, and by company plus a similar title, because reposts get new IDs.
3. **Screen** with the filter (section 5). Red means skip, and log the reason in Skipped. Yellow means show the user the evidence and let them pick. Green means package.
4. **Package** the tailored resume and letter (section 7), then run the hiring-manager scoring loop and add the tracker row.
5. **Referral first** when it applies (section 8).
6. **Apply** (sections 9 to 11). Claude fills the form; the user does their part and clicks Submit.
7. **Verify and log** (section 12).
8. **Suggested jobs.** After every submission, screen that site's suggested and similar jobs and the company's whole board. Log what passes as new rows; log the rest as skips.
9. **Reach out to the hiring manager** (section 8a): once per company, about the role with the best chance.
10. **Close the run:**
   - close finished tabs (in Cowork, keep one plain tab open: closing the last tab closes the pane, and some job-site sessions drop with it)
   - append to the run log
   - send a short digest (section 13)
   - always end with a referral follow-up list and the outreach notes waiting for the user's Send

## 5. Filter (the values come from the Guide)

- **Apply the Guide's rules** for job type, location and work mode, role family, pay floor, seniority and years, and its skip list.
- **Read the whole posting,** not only the summary. Deal-breakers often sit near the end: security clearance, citizenship or permanent residence, a required language, work authorization for another country, a fixed-term contract, on-site days, years of experience.
- **Senior roles:** follow the Guide strictly. If it allows them only on a strong fit, use a clear bar (for example an estimated hiring-manager score of 80 or more on a target role family). Skip the rest with the reason "Senior, fit not strong enough", and label the ones you keep as Senior in the digest.
- **Guide silent on something:** ask once, then record the answer in the Guide.
- **Not a reason to skip or hold, unless the Guide says so:**
  - the number of applications already sent to that company
  - an unfamiliar tech stack (list it as a gap instead)
- **Legitimacy traffic light:**
  - Red, never apply: fake company, a staffing agency with an unnamed client, a request for ID numbers, bank details or money, a chat-app recruiter, a suspicious link, or a closed posting.
  - Yellow, ask first: open a long time, evergreen wording, Easy Apply only, a tiny company, or missing pay disclosure where local law requires one.
  - Green: the company's own domain or ATS, pay shown, posted recently.
- **Waiting rule:** if the user hasn't answered about a job in 3 days, ask again in one short list.

## 6. Salary answers

Always read the ATS page's own pay box first. Follow the Guide's salary rule. If it has none, use the band midpoint when that is above the user's floor; otherwise use the floor. State the currency.

- **Clean figures:** round up to the next 5,000, and go a step higher when the band clearly allows it. Never give an exact midpoint such as 113,400.
- **No pay posted:** use the Guide's default, and its higher default for senior titles.
- **Only a foreign band posted:** convert it the way the Guide says, and flag it.
- **Level and relocation minimums** from the Guide apply even when the midpoint is lower.
- **The user's number for a specific job always wins.** Record it in the tracker Notes, so later calls with that company use the same figure.
- **Numeric boxes** (LinkedIn Easy Apply and many ATSs) take digits only: type `95000`, not "$95,000 base".

## 7. Resume and cover letter

- **Claims:** Bank only. Never invent a tool, metric, outcome or year.
- **Wording:** describe degrees, titles and employers exactly as the Bank states them. Respect the Bank's never-write list (for example confidential client names).
- **Resume:**
  - one page, unless the Guide says otherwise
  - summary has no project names and no metrics
  - one project of each kind
  - lead with the Bank item that best matches the posting
- **Contact line:** follow the Guide on what goes on the resume. Some users leave their phone number off.
- **Letters:**
  - three paragraphs, about 170 to 240 words, dated the day of applying
  - Gap sentences are transferable: say what the user hasn't done with that exact data or tool, then name the matching Bank work.
  - Never write "X would be new to me, keen to learn".
- **Humanizer:** run the bundled `humanizer/SKILL.md` rules on all prose (plus `python scripts/build_package.py --lint` on specs/answers). Fix repeated verbs and runs of sentences starting with "I".
- **Build:**
  - Use `scripts/build_package.py --config profile_config.json spec.json <job-folder>` (adapted from `templates/profile_config.example.json` and `templates/spec.example.json`) or the folder's build script.
  - Otherwise build the DOCX and PDF with document tools matching the layout of the user's newest resume, and verify `pages == 1`.
- **Hiring-manager scoring loop:**
  - Write one weighted rubric from the posting.
  - Score the resume, close gaps only from the Bank, and re-score.
  - Stop at 80, or when the Bank has nothing more.
  - Save it as `HM review - <Short>`.
  - If the score is under 80, list which true facts would close each gap.

## 8. Referrals

- Get the referral before applying. Never ask for one after applying.
- **Strong match (fit score 80 or above):**
  - If the Referral offers tab or the Guide lists a contact at that company, give the user the message for that contact first.
  - Otherwise, if the user uses a referral community (for example Blind's Tech Referrals channel), draft a short post. **Verify any `@Company` tag first** — some short names on Blind (such as a generic word) belong to an unrelated company on `/company/<Name>/`. Check that the profile matches before tagging.
  - No personal details in public posts.
- **Posts and messages** go out only with the user's yes. Once the user has applied, leave the post alone.
- **Wait limit:** if a referral contact or a post gets no reply within the Guide's limit (3 to 4 days by default), apply directly or post again. Every digest flags holds past the limit.
- **Staged posts go stale.** A post left in a composer tab for hours can fail silently after a site update. Reload and re-stage it right before handing it over, and after the user says it's posted, check that it's live (either open the live post URL or search Blind — users shouldn't have to announce they clicked Post).
- **A referral someone offered** stays pending until the user says otherwise. Apply through the referral link exactly as given.
- **Every run ends with a follow-up list:** recipient, job and ID, whether the user has applied, the message to paste, and the resume path.

## 8a. Hiring-manager outreach (after applying)

A short, personal note to the person most likely to hire for the role. It isn't a referral ask, so sending it after applying is fine.

- **One note per company per run,** about the role with the best chance (the highest hiring-manager score) among the user's applications there. Never one note per role.
- **Find the contact,** in this order:
  - the LinkedIn posting's "Meet the hiring team" or job poster
  - a person or email address named in the posting
  - for startups and small companies: the founder, CTO or engineering lead, from a read-only LinkedIn people search
  - big companies with no named contact: skip rather than guess
- **Write the note:**
  - the role applied for, one or two Bank facts that match it, and an offer to talk
  - only projects the user is comfortable discussing; the Guide lists any to leave out
  - describe the team's work only as the posting (or the contact's public posts) describes it, and the user's work in general terms; never claim "this is exactly what you do"
  - plain and short; run the humanizer rules
- **Channel:**
  - a LinkedIn "Free message" (Open Profile) when offered: it allows a subject and a longer note
  - otherwise a connection invite with a note (200 characters on free accounts, and only a few personalized invites a month; check the count LinkedIn shows)
  - email only to an address the company or posting publishes
  - never guess an email address, and never look for a personal phone number
- **Outreach card for the user:** the contact's name and profile link, the channel, the one role, its location, work mode, pay and posting date, and the note ready to send.
- **Claude drafts, the user sends.** Claude types the note into the message box or invite note, one tab per contact, and stops. The user reviews and clicks Send. Claude never clicks Send.
- **Log it:** add the recipient, profile link, role and note to the run's follow-up list and the job's tracker Notes, and mark it sent once the user confirms.

## 9. Who does what on an application

**Claude:**

- opens the form and fills every field from the Standard answers tab, the Form entries and the Bank
- uploads that job's own PDFs (Cowork), or tells the user exactly which file to attach (Chrome + Drive)
- answers consent questions the way the Guide says (the usual default is No or opt-out for AI screening, SMS, marketing and recording)
- declines non-essential cookies and unticks "Follow <company>" boxes
- starts filling as soon as the user says apply, with no extra confirmation round
- fills every optional field it has an answer for
- reads every field back against a fill checklist before hand-off: contact and address, each education and job entry with its dates, skills, languages, links, attached files, salary and each question. It hands off only when everything Claude owns is filled, and the hand-off names exactly what is left for the user
- after Submit, checks the candidate home for follow-up tasks some ATSs add, before closing the tab
- writes `Application answers - <Short>` in the job folder

**The user:**

- **Accounts:** passwords, account creation, verification codes, CAPTCHAs.
- **Legal boxes:** terms, acknowledgement, attestation and certification boxes, e-signatures.
- **Personal questions:** self-ID and demographics, accommodation, pronouns, citizenship and family questions.
- **Tests:** skill tests (proctored tests are the user's alone).
- **The final Submit.**

**LinkedIn Easy Apply** only when the Guide allows it or the user approves that job.

## 10. Accounts and passwords

- **Accounts register:** it lists every site with an account, its sign-in email and how sign-in works.
  - Check it before opening an application.
  - Add a row when the user creates an account, and update "Last used".
- **Claude never stores or types passwords.** That covers passwords, one-time codes and security answers, in any file, tracker cell or chat. Don't repeat a password the user mentions.
- **On a sign-in or sign-up screen:** type the email from the register the moment the page opens on the company's real ATS, then tell the user that only the password is left. The user types it or lets a password manager fill it.
- **Sign In, never Create Account.** Many ATS pages (Workday especially) open on Create Account, so switch to Sign In first. If sign-in fails, stay on Sign In and point the user to "Forgot your password?". Only the user decides to create an account. The register and the tracker don't prove that no account exists.
- **Sessions time out** on many ATSs with no "keep me signed in" option, so expect the user to sign in again every few days.
- **New accounts:** Claude fills the non-secret fields. The user sets the password, enters the code and ticks the terms box.
- **One password per site,** made by a password manager. Never one shared password for all job sites.
- **Locked account** (too many attempts): stop and tell the user. Don't retry.

## 11. Form-answer rules

- **Education and experience:**
  - Enter every degree and every job from the Form entries, even when the section is optional.
  - Check dates against the Form entries. Old profiles can carry stale dates; fix them.
  - A school missing from a list goes in as "Other".
  - A missing field of study or degree level: pick the closest option. Never leave a field blank for a missing option.
- **Skills and languages:**
  - Fill 15 to 25 skills that the Bank supports, from that job's resume.
  - Languages and levels come from the Standard answers tab.
- **Work authorization and sponsorship:**
  - Answer from the Standard answers tab.
  - If a question's wording doesn't fit the user's situation exactly (for example "no end date" for a permit holder), answer truthfully, explain in the text box, and flag it to the user.
- **Years of experience:**
  - Count them the way the Guide says.
  - Narrow questions: give the honest count and flag it.
- **Self-assessment dropdowns:** answer honestly from the Bank and flag any judgment call to the user.
- **Contact fields:** phone, country and city from the Standard answers tab. Address only when required.
- **Links:** fill every link field the user has an answer for.
- **Same employer, two stints** (for example a co-op, then a full-time job): enter them split only when the posting or form says co-ops or internships count; otherwise merge them. Decide on every application and note the choice. Never keep what a carried-over profile had.
- **Carried-over profiles** ("Use my last application", resume parsing): check each entry's order, dates and count against the Form entries, and delete empty or duplicate entries the parser made.
- **More than one address:** use the one the Guide maps to the job's region.
- **Search-as-you-type lists:** type whole words, then check the option that was picked. A partial word can land on a near miss (for example "Electr" picking Electrical Engineering).
- **No answer in the database:** ask the user once, then save it (section 3, "Keep it growing"). That includes small factual questions; never answer one on a guess.

## 12. Verify and track

**Confirm before marking anything Submitted:** check the success page or the job page.

- Greenhouse: the URL ends in `/confirmation`.
- Workday: the job page shows "You applied for this job on <date>".
- LinkedIn: "Application submitted".

If the tab was closed, ask, or check the job page. Log a submission as soon as you see its confirmation; don't leave it for the end of the run.

**Sleeping tabs can lose a form.** Chrome's Memory Saver discards idle tabs, and the reload wipes an unsubmitted form. Hand forms over promptly. If a tab reloaded, check the job page or the user's confirmation email before filling it again. The user can add ATS sites under Chrome Settings > Performance > "Always keep these sites active".

**Then update the tracker:**

- Set Application status to Submitted, fill Applied on and the account used, and append to Notes. Never overwrite a row.
- Job #N sits on sheet row N+1.
- If the folder has helper scripts for tracker edits, use them. Otherwise edit the cells directly.
- Log skipped jobs in the Skipped tab with a one-line reason.

## 13. Talking to the user

- **Keep messages visual and concise.** Avoid dense walls of text: use compact Markdown tables, short 1-line bullets, clean section spacing, and lead with what needs the user.
- **Tabs:**
  - List the user's tabs in order and say which one is in front.
  - Never switch the front tab while the user is working in one.
  - Keep few tabs open and close finished ones.
- **Hidden browser pane (Cowork):** uploads and Easy Apply need the pane showing. Ask the user to bring it back.
- **Attachments (Chrome + Drive):** name the exact file and its Drive folder.
- **Check before asking.** Before asking the user for anything, read the open tabs; they may have done it already.
- **A tool keeps failing:** propose the working alternative yourself (for example Claude in Chrome uploads when the pane's file picker won't open).
- **Digest header:** new rows by level (junior and intermediate vs senior), near misses skipped for pay, and holds past the referral limit.
- **Digest line per job:** `#NN Company: Role (City) | level | pay | fit | posted <date> (original <date>; repost or not) | apply via | flags | referral | link`.
- **End the digest with the list.** No closing question.

## 14. Interviews

- **Log every invite** in the tracker as soon as it arrives: date, time and time zone, interviewer, format and stage.
- **Quick-reference playbook.** Before each call, build a single-file HTML cheat-sheet from `templates/interview_playbook.html` so the user can glance at it on desktop or phone:
  - a one-screen quick card: the pitch, the pay ask (and the number already given on the form), start date and logistics, years of experience by skill, three stories, honest answers for the gaps, and questions to ask
  - then the likely questions by topic, each answered from the Bank and from the resume and letter that were sent
  - a search box, and a layout that works on a phone
- **One set of numbers.** Years per tool, dates and pay said on a call must match the resume sent and the Bank. After the call, compare the user's notes with the Bank. If a figure differs, say so and offer a short follow-up note that corrects it; the user sends it.
- **Mock interview** on request: one question at a time, with feedback after each answer.
- **Live build or pair-programming rounds:** aim for a rough working version by the halfway mark, then polish. Read each change aloud, and have an answer ready for how far the user trusts AI-written code.
- **After the call:** log the outcome, the next steps and anything promised in the tracker Notes.
