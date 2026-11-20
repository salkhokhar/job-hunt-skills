---
name: ats-whisperer
description: Fill job applications in the built-in browser or Claude in Chrome. Covers Workday, Greenhouse, Ashby, Gem, BambooHR, LinkedIn Easy Apply and Blind posts, with upload, dropdown and verification tricks.
---

# ATS Whisperer

The mechanics of filling application forms. The rules on what to answer, and who does what, are in the job-hunt-autopilot skill. This skill is the how.

It holds no personal details. Every answer comes from the user's own files: the Standard answers tab, the Form entries and the Accounts register.

It works with either browser. Section 1 covers the Cowork built-in browser pane; section 2 covers Claude in Chrome. The site notes from section 3 on apply to both.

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
  - On a sign-in screen, type the email from the Accounts register and stop. The user finishes; a password manager can fill the password.
  - Never type, read out or store a password.
- **Uploads:** Desktop Commander and the Open-dialog fill don't exist here.
  - If the session has a Chrome file-upload tool, try it and check that the filename shows on the page.
  - Otherwise the user attaches the file. Name the exact file and its Drive folder, so the user can download it from Drive first.
  - Ask at the right moment: first on iCIMS, SuccessFactors and Dayforce (their parsers overwrite the form), last everywhere else.
  - Gem's hidden-input trick (section 6) still needs a person to pick the file.
- **Dialogs:** never trigger alert, confirm or prompt boxes. They freeze the extension.
- **Job-board lookups** (no shell):
  - Open the API URL in a tab and read the JSON text. This works for Greenhouse (`boards-api.greenhouse.io/v1/boards/<board>/jobs`) and Ashby (`api.ashbyhq.com/posting-api/job-board/<board>`).
  - Workday's search is a POST: run `fetch` from a tab on the same Workday site.
- **Pane rules don't apply.** The hidden-pane and front-tab upload rules in section 1 are Cowork only. Chrome just needs to be open.
- **Stuck:** after two or three failed tries at the same step, stop and ask the user.

## 3. Greenhouse (job-boards.greenhouse.io and company embeds)

- **Questions ahead of time:** `https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>?questions=true`
- **Text fields:** `__set`.
- **Selects (react-select):**
  - Scroll the `.select__control` to the centre.
  - Real-click it. For searchable lists, real-type a filter.
  - JS-click the `.select__option` whose text matches.
  - Never press Return on a closed menu: it can trigger validation or a submit.
- **Phone country (`#country`):** type the user's country, pick the option with its dial code, then `__set('phone','<digits>')`.
- **Location (`#candidate-location`):** type the user's city and pick the matching "City, Region, Country" option.
- **Education:**
  - Click "Add another" once for each extra degree.
  - Fill `school--N`, `degree--N` and `discipline--N` from the Form entries. A school missing from the list goes in as "Other".
  - Years go in `start-year--N` and `end-year--N`.
- **"How did you hear"** is sometimes plain text: check `closest('.select__control')`.
- **Attestation checkboxes and Submit** are the user's.
- **reCAPTCHA:** it can expire a few minutes after load. If Submit errors, reload and refill quickly.
- **Company-embedded boards:**
  - Open them from the company's own careers list. Some only load with the source parameter in that link (`&gh_src=...`); without it the page says "Position not found".
  - These forms often use plain native `<select>` elements.
- **Confirmation:** the URL ends in `/confirmation`, or the page shows "Thank you for applying".

## 4. Workday (*.myworkdayjobs.com)

- **Start:** Apply, then "Use My Last Application" (`.../apply/useMyLastApplication`), or "Apply Manually" the first time.
  - The page opens on Create Account. Click the "Sign In" button to switch.
  - Set `input[data-automation-id=email]` to the email from the Accounts register and hand over for the password.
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
  - When done: Delete to clear the box, Escape, click blank space.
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
- **Dates:** focus the month input and real-type MMYYYY (for example `012018`). Check carried-over dates against the Form entries.
- **Files:**
  - Remove old ones with `[data-automation-id=delete-file]`. Upload the resume and the letter into the same area.
  - The upload button is `[data-automation-id=select-files]`.
- **Websites:** "Add Another" adds an `input[id$=--url]`. LinkedIn goes in `socialNetworkAccounts--linkedInAccount`.
- **Typical questions:**
  - Work entitlement, sponsorship and previous employment: from the Standard answers tab.
  - AI-screening consent: No, unless the user says otherwise.
  - Certification and pre-employment screening, accommodation, gender and terms are the user's.
- **Verify:** after Submit the tab lands on Candidate Home. The job page then shows "You applied for this job on <date>".

## 5. Ashby

- Text fields: `__set`.
- Yes/No buttons and radios: JS click.
- Upload File: needs a real click and a file pick.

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
  - Click "Upload resume" and upload the tailored PDF.
  - Confirm the checked radio shows that file.
  - There is usually no cover letter slot.
- **Questions page:** answer from the Standard answers tab. Real-type numeric answers, and flag judgment calls.
- **Review page:** untick "Follow <company>". The user clicks "Submit application".
- **Verify:** the job page shows "Application submitted".

## 9. Blind referral post (only with the user's yes)

- **Channel:** `https://www.teamblind.com/channels/tech-referrals`. Click "Write a Post".
- **Title:** `input[name=title]`. **Body:** `textarea[name=content]`. Real-type both.
- **Company chip:** use the "@" toolbar button, which opens a company search. Typing "@" in the body does nothing. If the search shows "No results", close it and post untagged after telling the user.
- **Leave "Hide company name" unticked:** it costs credits.
- **Post:** if Blind suggests Resume Review, choose "Keep & Post".
- **Record** the post URL in the tracker (column M) and the job folder.

## 10. Other ATSs (short notes)

- **iCIMS:**
  - Upload the resume first: the parser overwrites form data.
  - The form may sit in `iframe#icims_content_iframe`.
  - "Unexpected error" on Update Profile: hand it to the user with the full field list.
- **SuccessFactors:** upload documents first. Picklists open with a JS click.
- **Dayforce:** Replace Resume re-runs the import and can wipe personal info and experience or education entries. Check and restore them every time.
- **Avature and Eightfold:** swap the profile resume before applying. Check the phone country.
