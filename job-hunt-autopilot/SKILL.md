---
name: job-hunt-autopilot
description: Run anyone's job search end to end, in Cowork or with Claude in Chrome plus Google Drive. Interview the user to build their profile, find and screen roles, tailor resume and letter, get referrals, fill applications, verify and track.
---

# Job Hunt Autopilot

A repeatable way to find, package, submit and track job applications. Claude does the searching, screening, writing, form filling and bookkeeping. The user makes every decision that commits them (accounts, consents, attestations, Submit).

This skill holds no personal details. Everything about the user (background, targets, pay floor, contacts) lives in the user's own files (section 2), which the first-run interview builds (section 3). The newest instruction from the user always wins: follow it, and write it into the Guide.

## 1. Pick the setup first

The rules are the same in both setups; only the tools differ. At the start of every chat, check which tools are present and tell the user which setup is in use.

| Job | Cowork setup | Chrome + Drive setup |
|---|---|---|
| Files | The `Job Applications` folder on the linked computer | The same folder tree in Google Drive, through the Drive connector |
| Tracker | A spreadsheet file in that folder | A Google Sheet with the same tabs and columns, edited through the Google Sheets connector |
| Resume and letter | Built on the computer (a build script if the folder has one) | Built with code execution and file creation, then saved to the job's Drive folder |
| Browser | The built-in browser pane | Claude in Chrome, in the user's own Chrome |
| File uploads | Open-dialog fill through Desktop Commander | The user attaches the file, or the extension's upload tool if the session has one |
| Job-board lookups | A shell on the computer | Open the API URL in a Chrome tab, or web fetch |
| Sign-ins | The user signs in inside the pane | Chrome is usually signed in already; the user handles any new sign-in |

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
| `_tools/Job Search Guide` | Targets and rules: role families, locations, work mode, pay floor, seniority and years rule, skip list, resume and letter preferences, approvals |
| `_tools/Experience and Projects Bank` | Every claim allowed on a resume, letter or form, in approved wording, plus a never-write list |
| `_tools/Form entries` | Exact text and dates for work-experience and education sections |
| `_tools/Accounts register` | Sites with an account and each one's sign-in email. No passwords |
| `Job Applications Master Tracker` | Tabs: Applications, Skipped, Standard answers, Referral offers, Career pages |
| `_runs/<date> run` | The run log |
| `<#> - <Company> - <Role>/` | One folder per job (contents below) |

- **Standard answers tab:** contact details, links, work authorization, salary ask, notice period, languages and self-ID. Self-ID answers live only there. Never copy them into files or chat.
- **Applications tab columns, A to S:**
  - A to E: #, Company, Role, Location, Salary
  - F to K: Posted, Fit, Apply via, LinkedIn URL, Apply URL, Folder
  - L to N: Referral status, Referral contact / notes, Referral asked on
  - O to S: Application status, Applied on, Account needed / created, Notes, Job ID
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
- City, region and country. Full address (used only when a form requires it).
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
- Seniority levels to target and to skip.
- Years of experience: what counts (research, co-ops, freelance), and the number to give on forms.
- Industries or companies to favour.
- Skip list: companies and role types to skip (for example staffing agencies, customer-facing roles, roles needing a language they don't speak).
- Deal-breakers: travel, shifts, on-call, clearance.

#### Round D: pay (to the Guide and Standard answers)

- Pay floor and currency. Jobs with a posted maximum below it get skipped.
- How to answer salary questions: a fixed number, the posted midpoint, or the floor.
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

1. **Find.**
   - Signed-in LinkedIn search for the Guide's locations and role terms, posted in the past 24 to 48 hours.
   - Also cover company job boards (Greenhouse, Ashby and Workday APIs) and links the user sends.
   - LinkedIn is read-only. If its guest API returns 429, never retry it. No spoofed headers.
2. **Dedupe** against the tracker by job ID and by company plus a similar title, because reposts get new IDs.
3. **Screen** with the filter (section 5). Red means skip, and log the reason in Skipped. Yellow means show the user the evidence and let them pick. Green means package.
4. **Package** the tailored resume and letter (section 7), then run the hiring-manager scoring loop and add the tracker row.
5. **Referral first** when it applies (section 8).
6. **Apply** (sections 9 to 11). Claude fills the form; the user does their part and clicks Submit.
7. **Verify and log** (section 12).
8. **Suggested jobs.** After every submission, screen that site's suggested and similar jobs and the company's whole board. Log what passes as new rows; log the rest as skips.
9. **Close the run:**
   - append to the run log
   - send a short digest
   - always end with a referral follow-up list

## 5. Filter (the values come from the Guide)

- **Apply the Guide's rules** for job type, location and work mode, role family, pay floor, seniority and years, and its skip list.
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
- **Humanizer:** run the humanizer skill on all prose. Fix repeated verbs and runs of sentences starting with "I".
- **Build:**
  - If the folder has a build script, use it.
  - Otherwise build the DOCX and PDF with the document tools, matching the layout of the user's newest resume.
  - Check the page count in the PDF.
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
  - Otherwise, if the user uses a referral community (for example Blind's Tech Referrals channel), draft a short post.
  - No personal details in public posts.
- **Posts and messages** go out only with the user's yes. Once the user has applied, leave the post alone.
- **A referral someone offered** stays pending until the user says otherwise. Apply through the referral link exactly as given.
- **Every run ends with a follow-up list:** recipient, job and ID, whether the user has applied, the message to paste, and the resume path.

## 9. Who does what on an application

**Claude:**

- opens the form and fills every field from the Standard answers tab, the Form entries and the Bank
- uploads that job's own PDFs (Cowork), or tells the user exactly which file to attach (Chrome + Drive)
- answers consent questions the way the Guide says (the usual default is No or opt-out for AI screening, SMS, marketing and recording)
- declines non-essential cookies and unticks "Follow <company>" boxes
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
- **On a sign-in or sign-up screen:** type the email from the register, then hand over. The user types the password or lets a password manager fill it.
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
- **No answer in the database:** ask the user once, then save it (section 3, "Keep it growing").

## 12. Verify and track

**Confirm before marking anything Submitted:** check the success page or the job page.

- Greenhouse: the URL ends in `/confirmation`.
- Workday: the job page shows "You applied for this job on <date>".
- LinkedIn: "Application submitted".

If the tab was closed, ask, or check the job page.

**Then update the tracker:**

- Set Application status to Submitted, fill Applied on and the account used, and append to Notes. Never overwrite a row.
- Job #N sits on sheet row N+1.
- If the folder has helper scripts for tracker edits, use them. Otherwise edit the cells directly.
- Log skipped jobs in the Skipped tab with a one-line reason.

## 13. Talking to the user

- **Keep messages short.** Lead with what needs the user.
- **Tabs:**
  - List the user's tabs in order and say which one is in front.
  - Never switch the front tab while the user is working in one.
  - Keep few tabs open and close finished ones.
- **Hidden browser pane (Cowork):** uploads and Easy Apply need the pane showing. Ask the user to bring it back.
- **Attachments (Chrome + Drive):** name the exact file and its Drive folder.
- **Digest line per job:** `#NN Company: Role (City) | pay | fit | posted | apply via | flags | referral | link`.
