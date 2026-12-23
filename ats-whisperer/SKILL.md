---
name: ats-whisperer
description: Fill job applications in the built-in browser or Claude in Chrome. Covers Workday, Greenhouse, Ashby, Gem, BambooHR, SuccessFactors, iCIMS, Dayforce, LinkedIn Easy Apply and job search, and Blind posts, with upload, dropdown and verification tricks.
---

# ATS Whisperer

The mechanics of filling application forms. The rules on what to answer, and who does what, are in the job-hunt-autopilot skill. This skill is the how.

It holds no personal details. Every answer comes from the user's own files: the Standard answers tab, the Form entries and the Accounts register.

It works across three browser setups: Section 1 covers Cowork's built-in pane, Section 2 covers Claude in Chrome, and Section 2a covers `chrome-devtools-mcp` (Antigravity / Cursor / Claude Code). Site notes from Section 3 on apply to all of them.

## 1. Cowork: the built-in browser pane

- **File uploads** only open for the front tab, and only while the pane is displayed. Check with `tabs_context`. If the pane is hidden, ask the user to bring it back (Ctrl+Shift+B on Windows, Cmd+Shift+B on Mac).
- **Background tabs:**
  - They accept JS, and real typing and clicks through the computer tool.
  - Scrolling there is unreliable.
  - react-select menus won't open from synthetic events.
  - File choosers never open.
- **Coordinates:**
  - After any page change, take a fresh screenshot before clicking at a coordinate.
  - Convert a JS rect to the screenshot frame: `x*<frame width>/innerWidth`, `y*<frame height>/innerHeight`.
- **Navigation:** navigate inside the existing tab. Clicking a link inside a form wipes the form.
- **The user's front tab:** never switch it while the user is answering something in it. Do upload work in a quick window, then put that tab back in front.

### Uploading a file (Windows Open dialog, Cowork only)

This needs Desktop Commander and a small PowerShell UI-automation helper that finds the Open dialog and types a path into it (`Find-OpenDialog`, `Fill-OpenDialog`). If that isn't set up, ask the user to pick the file.

1. Bring the tab to the front, scroll the upload button into view, and real-click it.
2. Run this in the PowerShell session, where `$J` is the Job Applications path:

```powershell
$p=(Get-ChildItem "$J\<#>*\<Full Name> - Resume - <Short>.pdf").FullName
$ok='no dialog'; for($i=0;$i -lt 10;$i++){ Start-Sleep 1; $d=(Find-OpenDialog); if($d){ $ok="found:"+$d.Current.Name; if($d.Current.Name -eq 'Open'){ Fill-OpenDialog $p; $ok="filled"}; break } }; $ok
```

- Never use `$j` as a variable: PowerShell names are case-insensitive, so `$j` overwrites `$J`.
- Only fill a dialog titled "Open". A "Save" dialog could overwrite a file.
- "no dialog" means the click missed, or the pane is hidden or in the background.
- If every site returns "no dialog" (some builds open the picker only for a physical mouse click), stop retrying and upload through Claude in Chrome instead (section 2).
- Run one waiter per file, and check the file on the page before starting the next. A queued waiter that times out can drop the next file on the wrong site.

3. Verify that the filename appears on the page, or that `input.files[0].name` is set.

### Helpers (both browsers)

```js
// native text setter (Greenhouse, Ashby, Gem, BambooHR, Workday text boxes)
const S=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
window.__set=(id,v)=>{const e=document.getElementById(id); e.focus(); S.call(e,v);
  e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); e.blur(); return e.value;};
// textareas: Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set
```

## 2. No Cowork: Claude in Chrome

The forms, selectors and JS helpers are the same. These parts differ:

- **Start:** read the open tabs first, then work in a new tab. Don't reuse the user's tabs unless asked.
- **Sign-ins:**
  - This is the user's own Chrome, so many sites are already signed in.
  - On a sign-in screen, type the email from the Accounts register right away and stop. The user finishes; a password manager can fill the password.
  - If the page opened on Create Account, switch to Sign In first. Never switch to Create Account yourself.
  - Never type, read out or store a password.
- **Uploads:** Desktop Commander and the Open-dialog fill don't exist here.
  - If the session has a Chrome file-upload tool, use it on the page's `input[type=file]` (get its ref from find or read_page) and check that the filename shows on the page.
  - The tool only takes files the session itself can read. In a cloud session linked to the computer, copy the PDFs into the session first, then pass those paths.
  - Never click a button that opens the native file picker. Look for the hidden input instead; some sites add it only after a "Replace" or "From device" click.
  - For inputs inside a shadow root, or created only when a button runs, see sections 8 (LinkedIn) and 10 (SuccessFactors).
  - Otherwise the user attaches the file. Name the exact file and its Drive folder, so the user can download it from Drive first.
  - Ask at the right moment: first on iCIMS, SuccessFactors and Dayforce (their parsers overwrite the form), last everywhere else.
  - Gem's hidden-input trick (section 6) still needs a person to pick the file.
- **Dialogs:** never trigger alert, confirm or prompt boxes. They freeze the extension.
- **Sleeping tabs:** Chrome's Memory Saver discards idle tabs, and the reload wipes an unsubmitted form. Fill and hand over promptly, or ask the user to add the ATS sites under Settings > Performance > "Always keep these sites active".
- **JS tool limits:**
  - Long return strings get cut off, so return an array of short strings.
  - Output that looks like cookies or query strings can be blocked; swap `=` for `:` before returning it.
  - A call times out after about 45 seconds, but the page script keeps running. Chunk long loops, and check the page state before running one again.
- **Job-board lookups** (no shell):
  - Open the API URL in a tab and read the JSON text. This works for Greenhouse (`boards-api.greenhouse.io/v1/boards/<board>/jobs`) and Ashby (`api.ashbyhq.com/posting-api/job-board/<board>`).
  - Workday's search is a POST: run `fetch` from a tab on the same Workday site.
- **Pane rules don't apply.** The hidden-pane and front-tab upload rules in section 1 are Cowork only. Chrome just needs to be open.
- **Stuck:** after two or three failed tries at the same step, stop and ask the user.

## 2a. Antigravity / MCP (`chrome-devtools-mcp`)

- **Dedicated CDP Chrome:** Launch a dedicated profile via `scripts/ensure_chrome_cdp.ps1` (`127.0.0.1:9223`) so automated sweeps and form fills run without permission popups or colliding with daily personal Chrome tabs.
- **MCP config for file uploads:** Add both `--browserUrl` and `--workspace` to your MCP server config and restart the client so `upload_file` can attach resume/cover-letter PDFs directly from `Job Applications`:
  ```json
  "args": ["-y", "chrome-devtools-mcp@latest", "--browserUrl", "http://127.0.0.1:9223", "--workspace", "<Job Applications path>"]
  ```
- **Page workflow:** Call `list_pages`, `take_snapshot(pageId)` for element `uid`s, interact with `fill` / `click` / `upload_file` / `evaluate_script`, and **always take a fresh `take_snapshot(pageId)` afterward** to verify values actually committed in React/SPA inputs.
- **No silent browser waits:** If a page script loops in the background (such as LinkedIn guest search across many queries), either await bounded chunks inside `evaluate_script` or set an agent timer (`schedule`) before yielding your turn — never write *"waiting N seconds"* and end a turn with no active timer or tool call, which leaves scheduled runs idle before writing results.
- **Read-back after user uploads:** Whenever the user attaches a resume manually (or after any autofill runs), inspect all form fields again with `take_snapshot(pageId)` — ATS resume parsers frequently uppercase names or overwrite location fields.

## 3. Greenhouse (job-boards.greenhouse.io and company embeds)

- **Questions ahead of time:** `https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>?questions=true`
- **Text fields:** `__set`.
- **Selects (react-select):**
  - Scroll the `.select__control` to the centre.
  - Real-click it. For searchable lists, real-type a filter.
  - JS-click the `.select__option` whose text matches. If that doesn't commit (some boards' self-ID menus), take a fresh screenshot and click the option by coordinates.
  - Never press Return on a closed menu: it can trigger validation or a submit.
- **Phone country (`#country`):** type the user's country, pick the option with its dial code, then `__set('phone','<digits>')`.
- **Location (`#candidate-location`):** type the user's city and pick the matching "City, Region, Country" option. Typed text without a picked option isn't saved.
- **Education:**
  - Click "Add another" once for each extra degree.
  - Fill `school--N`, `degree--N` and `discipline--N` from the Form entries. A school missing from the list goes in as "Other".
  - Years go in `start-year--N` and `end-year--N`.
- **"How did you hear"** is sometimes plain text: check `closest('.select__control')`.
- **Attestation checkboxes and Submit** are the user's. So are acknowledgement dropdowns (export control, for example), even when they look like an ordinary select.
- **reCAPTCHA:** it can expire a few minutes after load. If Submit errors, reload and refill quickly.
- **Company-embedded boards:**
  - Open them from the company's own careers list. Some only load with the source parameter in that link (`&gh_src=...`); without it the page says "Position not found".
  - These forms often use plain native `<select>` elements.
- **Confirmation:** the URL ends in `/confirmation`, or the page shows "Thank you for applying".

## 4. Workday (*.myworkdayjobs.com)

- **Start:** Apply, then "Use My Last Application" (`.../apply/useMyLastApplication`), or "Apply Manually" the first time.
  - The page often opens on Create Account. Click "Sign In" to switch, and never go back to Create Account. If sign-in fails, point the user to "Forgot your password?".
  - Set `input[data-automation-id=email]` to the email from the Accounts register right away, and hand over for the password.
- **Carried-over data:** "Use My Last Application" brings the last draft back as it was (education order, split or merged jobs, old dates), and resume parsing adds empty or duplicate entries. Check every entry against the Form entries and delete the junk.
- **Next page:** `document.querySelector('[data-automation-id="pageFooterNextButton"]').click()`. Wait 4 to 7 seconds, then read the error banner and the active step.
- **Dropdown buttons (`aria-haspopup=listbox`):** JS-click the button, then JS-click a `[role=option]`. Look only in a visible `[role=listbox]` that is not `activeListContainer` and not inside `selectedItemList`.

```js
window.__sel=async(id,re)=>{const b=document.getElementById(id); if(b.getAttribute('aria-expanded')!=='true') b.click();
  await new Promise(r=>setTimeout(r,700));
  const lb=[...document.querySelectorAll('[role=listbox]')].filter(l=>l.offsetParent&&!l.closest('[data-automation-id=selectedItemList]')&&l.getAttribute('data-automation-id')!=='activeListContainer');
  const o=lb.flatMap(l=>[...l.querySelectorAll('[role=option]')]).find(x=>re.test(x.innerText.trim()));
  if(!o) return 'noopt'; o.click(); await new Promise(r=>setTimeout(r,500)); return b.innerText.trim();};
```

- **Source ("How did you hear"):**
  - Some tenants use a button listbox. Real-click it first, then pick, for example "Social Network: Linkedin" or "Job Board".
  - Others use a search box. Real-type "LinkedIn", press Enter, and pick the option.
- **Skills (`#skills--skills`):** synthetic input does not run the search.
  - Each skill: `focus()` and `select()` the box, real-type the term, real Enter, wait about 1.3 s, then JS-click the matching `[role=option]` (skip ones already shown as pills).
  - The box keeps the typed term after each pick, so the next search runs on both terms. After each pick, `select()` the box text and press Delete. Never press Backspace in an empty box: it removes the last chosen pill.
  - When done: Escape, click blank space, and read the pills back.
  - Catalog names differ from everyday names. Examples that work:
    - Python (Programming Language), Machine Learning (ML), Deep Learning
    - Large Language Models (LLMs), Generative AI, Natural Language Processing (NLP), Computer Vision
    - Retrieval-Augmented Generation, Prompt Engineering
    - PyTorch, Tensorflow, scikit-learn, Pandas Python Library, Python Numpy
    - Structured Query Language (SQL), PostgreSQL
    - Docker (Software), Git, Microsoft Azure, Amazon Web Services (AWS), Continuous Integrations
  - If a skill has no catalog entry, leave it out.
- **Languages:** click Add for each language, then:
  - Set `<id>--language`.
  - Set every proficiency button (Reading / Speaking / Writing, or one Overall) to the user's level, for example "5 - Fluent" or "1 - Beginner".
  - Tick `<id>--native` where it applies.
- **Dates:** click the month section, real-type MMYYYY (for example `012018`), then press Tab. Never set dates with the JS value setter: the digits show, but Workday keeps "Invalid Date" and blocks Save and Continue. If a date is stuck, delete that panel, add it again and type the dates. Check carried-over dates against the Form entries.
- **Files:**
  - Remove old ones with `[data-automation-id=delete-file]`. Upload the resume and the letter into the same area.
  - The upload button is `[data-automation-id=select-files]`. If its picker won't open from the pane, use Chrome's file-upload tool on the page's `input[type=file]`.
  - Deleting a file asks for confirmation in the page. Confirm only for the file you meant to remove.
- **Websites:** "Add Another" adds an `input[id$=--url]`. LinkedIn goes in `socialNetworkAccounts--linkedInAccount`.
- **Typical questions:**
  - Work entitlement, sponsorship and previous employment: from the Standard answers tab.
  - AI-screening consent: No, unless the user says otherwise.
  - Certification and pre-employment screening, accommodation, gender and terms are the user's.
- **Verify:** after Submit the tab lands on Candidate Home. The job page then shows "You applied for this job on <date>".
- **Post-submit tasks:** some tenants add a task to Candidate Home after every application (a personal-information form, for example). Open My Tasks and fill it from the Standard answers before closing the tab; its Submit is the user's.

## 5. Ashby

- Text fields: `__set` (or React native `HTMLInputElement`/`HTMLTextAreaElement` value setter in `evaluate_script`, then read back via `take_snapshot` — typing or autofilling can silently leave controlled multi-line textareas blank in React state).
- **Post-autofill overwrite warning:** Ashby's `Autofill from resume` / file attach often overwrites `Full Name` into ALL CAPS and resets `Location*` to the city/region string on the PDF instead of the autocomplete option. Always fix and verify `Full Name` and `Location*` (pick from Ashby's autocomplete dropdown) **after** the resume PDF is attached.
- Yes/No buttons and radios: JS or MCP click.
- No cover-letter field: if the Guide allows it, paste the letter into the "Anything else" or additional-information box.
- Upload File: needs a real click + file pick, or `upload_file` (when `--workspace` is configured) on the hidden input. Verify the attached filename displays cleanly above `Delete file` / `Replace`.

## 6. Gem (jobs.gem.com)

- **Text fields:** `__set` on the inputs in order: first name, last name, email, LinkedIn, phone, location, preferred name, salary.
- **Location:** plain text. Real-type "City, Region, Country".
- **Custom selects:** buttons showing "Select an option". JS-click the button, then JS-click the option text.
- **Radios:** JS-click their labels. Choose "do not consent" for AI and biometric screening and for interview recording, unless the user says otherwise.
- **Upload:** the drop zone uses `showOpenFilePicker`, which fails in the built-in browser (`NotAllowedError: getFile`). The fix:

```js
const f=document.querySelector('input[type=file]');
f.style.cssText='display:block !important;position:fixed;left:200px;top:300px;width:300px;height:80px;opacity:1;z-index:2147483647;';
// real-click inside that box, pick the file, then: f.style.cssText='display:none;'
```

- **Final button:** tell the user to click "Apply without saving". "Apply and save" creates a Gem profile.

## 7. BambooHR (<company>.bamboohr.com/careers/<id>)

- Click "Apply for This Job" first.
- **Text fields:** `__set`. Field IDs re-render, so look them up by label.
- **Address:** required.
- **Province and Country:** these are `button.fab-SelectToggle`. Real-click, then JS-click the menu item.
- **Date Available:** real-type MM/DD/YYYY (today plus the user's notice period), then Escape.
- **Resume:** real-click "Choose File".
- **reCAPTCHA and Submit:** the user's.
- **Confirmation:** the page shows "Thank You / Your application was ...".

## 8. LinkedIn Easy Apply (only with the user's approval for that job)

- In Cowork, the modal opens only in the front tab with the pane displayed.
- The modal sits in the shadow root of `#interop-outlet`. Query across the shadow roots:

```js
const roots=[document,...[...document.querySelectorAll('*')].filter(e=>e.shadowRoot).map(e=>e.shadowRoot)];
window.__q=s=>roots.flatMap(r=>[...r.querySelectorAll(s)]);
```

- **Contact page:** switch the email `<select>` to the user's application email; LinkedIn may default to another address. Check the phone country.
- **Resume page:**
  - Upload the tailored PDF and confirm the checked radio shows that file.
  - There is usually no cover letter slot.
  - In Chrome, the newer dialog has no file input in the page. Its "Upload resume" button creates a detached input and clicks it, so the file-upload tool has nothing to target, and a real click would open the native picker. Capture the input instead:

```js
// 1. capture the input LinkedIn creates, instead of letting it open the picker
window.__pc=HTMLInputElement.prototype.click; window.__ps=HTMLInputElement.prototype.showPicker;
function grab(){ if(this.type!=='file') return __pc.call(this);
  this.id='claude-li-file'; this.style.cssText='display:block;width:240px;height:32px;';
  const d=__q('[role=dialog]').find(x=>x.offsetParent);   // the modal hides everything outside itself
  (d.querySelector('h2')?.parentElement||d).appendChild(this); }
HTMLInputElement.prototype.click=grab; HTMLInputElement.prototype.showPicker=grab;
// 2. JS click: there is no user gesture, so the native picker can't open even if the capture fails
__q('button').find(b=>/upload resume/i.test(b.innerText)).click();
```

  - Then find `#claude-li-file`, upload the PDF to its ref, and wait for "Resume uploaded successfully".
  - Clean up: remove the input, then restore `HTMLInputElement.prototype.click=__pc` and `HTMLInputElement.prototype.showPicker=__ps`.
- **Questions page:** answer from the Standard answers tab. Real-type numeric answers, and flag judgment calls. Salary boxes are often numeric only: digits, with no currency sign or words.
- **Review page:** untick "Follow <company>". The user clicks "Submit application".
- **Verify:** the job page shows "Application submitted".
- **Saved resumes pile up.** LinkedIn keeps every resume uploaded through Easy Apply, and an old one can stay selected. Clear them out only after listing them to the user and getting a yes. Deleting a saved resume doesn't affect applications already sent. File names repeat, so check the count after each delete rather than the name.

## 8a. LinkedIn job search and posting details (read-only)

- **Guest search** returns job cards as HTML, about 10 per page:
  `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=<terms>&location=<place>&geoId=<id>&f_TPR=r86400&f_JT=F&f_E=2%2C3&start=0`
  - `f_TPR=r<seconds>` sets the posting window, `f_JT=F` is full-time, `f_WT=2` is remote, and `f_E` is the experience level (1 internship, 2 entry, 3 associate, 4 mid-senior). The level filter is loose; screen titles too.
  - Pull the job ID, title, company, place and date out of the cards with a regex.
  - Run the fetch loop from a static LinkedIn page such as `https://www.linkedin.com/robots.txt`. The jobs app reloads itself and wipes anything stored on `window`.
  - Page slowly. On a 429, stop for the day.
- **Posting details,** for a signed-in user: `/voyager/api/jobs/jobPostings/<id>?decorationId=com.linkedin.voyager.deco.jobs.web.shared.WebFullJobPosting-65`, with the `csrf-token` header set to the JSESSIONID cookie value (quotes removed).
  - `listedAt` against `originalListedAt` tells a repost from a fresh posting.
  - `applyMethod` shows Easy Apply or the company's own apply URL.
  - `description.text` is the full posting.

## 9. Blind referral post (only with the user's yes)

- **Channel:** `https://www.teamblind.com/channels/tech-referrals`. Click "Write a Post".
- **Title:** `input[name=title]`. **Body:** `textarea[name=content]`. Real-type both.
- **Composer broken after a site update** (the channel menu and company search do nothing, and the console shows "Server Action not found"): reload once. If it still fails, keep the draft and let the user post from the app.
- **Company chip (verify before tagging!):** use the "@" toolbar button, which opens a company search. Typing "@" in the body does nothing. Always check `https://www.teamblind.com/company/<Slug>` (or confirm the company profile subtitle) first — short or common names often belong to unrelated companies (for example a consumer retail site vs. a SaaS company). If no genuine tag matches, post untagged after telling the user.
- **Leave "Hide company name" unticked:** it costs credits.
- **Post:** if Blind suggests Resume Review, choose "Keep & Post".
- **Stage late and verify live:** Re-stage a post right before handing it over, never hours ahead. On subsequent turns, check open tabs (`teamblind.com/post/...`) automatically — if the user posted it, extract the live URL and reply count without making them announce it.
- **Record** the post URL in the tracker (column M) and the job folder.

## 10. Other ATSs (short notes)

- **iCIMS:**
  - Upload the resume first: the parser overwrites form data.
  - The form may sit in `iframe#icims_content_iframe`.
  - "Unexpected error" on Update Profile: hand it to the user with the full field list.
  - Start from the job page's "Apply for this job online" link. Opening the login's embedded URL (`?in_iframe=1`) as a full page loops back to the login.
- **SuccessFactors:** upload documents first. Picklists open with a JS click.
  - The newer UI (UI5 web components) keeps the file input inside a shadow root, where find and the file-upload tool can't reach it. Pass the file through a proxy input:

```js
const deep=r=>{const i=r.querySelector('input[type=file]'); if(i) return i;
  for(const e of r.querySelectorAll('*')) if(e.shadowRoot){const x=deep(e.shadowRoot); if(x) return x;} return null;};
const host=[...document.querySelectorAll('*')].find(e=>e.tagName.toLowerCase().startsWith('ui5-file-uploader')&&e.offsetParent);
const target=deep(host.shadowRoot||host);
const proxy=Object.assign(document.createElement('input'),{type:'file',id:'claude-proxy-file'});
document.body.appendChild(proxy);
proxy.addEventListener('change',()=>{target.files=proxy.files;
  for(const t of ['input','change']) target.dispatchEvent(new Event(t,{bubbles:true,composed:true}));});
```

  - Then find the proxy (it shows as a file button), upload to it, check that the page lists the file, and remove the proxy.
  - UI5 dropdowns: click the arrow at the right edge, then click the option by coordinates.
- **Dayforce:** upload the resume first. Its import parses the file and overwrites or capitalizes fields already typed, and Replace Resume runs it again, which can wipe personal info and experience or education entries. Fill everything after the upload and read it all back.
- **Avature and Eightfold:** swap the profile resume before applying. Check the phone country.
