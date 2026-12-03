# Portals, ATS boards and remote boards

Works for any occupation and any country. Pick sources from the user's `profile.yml` (roles, locations, remote regions). Never type passwords or create accounts. Anything needing an account is `NEEDS_YOUR_INPUT` with the URL. Don't use `get_page_text` on big listing pages (it floods context): pull title, company and location rows with a targeted `javascript_tool` selector.

## Choosing portals

1. Always: LinkedIn (`linkedin.md`), Indeed, Google Jobs/`site:` searches of ATS boards (Way 6), company career pages for employers the user names.
2. Add the regional boards for each country in `search.locations` (table below). If a country is not listed, run `WebSearch` for "<country> <occupation> job board" and use the top two or three boards that do not require paying.
3. Add remote boards when `remote_regions` is set.
4. Occupation-specific boards matter for non-tech roles (health, trades, education, finance, creative). Search for "<occupation> job board <country>" once, and save good finds to `$APPLY_JOBS_HOME/boards-notes.md` for later runs.
5. After about three runs, compare yield per portal in the summaries and spend the time budget on the portals that produced applications.

### Regional boards (examples, not a complete list)

| Region | Boards |
|:--|:--|
| Worldwide | LinkedIn, Indeed (country sites such as `uk.indeed.com`, `ca.indeed.com`, `in.indeed.com`), Glassdoor, Google Jobs |
| India | Naukri, Instahyre, Foundit, Hirist, Cutshort, Wellfound |
| UK and Ireland | Reed, Totaljobs, CV-Library, IrishJobs, NHS Jobs (health) |
| USA and Canada | ZipRecruiter, Monster, Dice (tech), USAJOBS (government), Job Bank Canada |
| Europe | StepStone (DE, NL, BE), Welcome to the Jungle (FR), InfoJobs (ES), Jobs.ch (CH), Xing (DACH) |
| Middle East | Bayt, GulfTalent, Naukri Gulf |
| Asia-Pacific | JobStreet (SG, MY, PH, ID), JobsDB (HK, TH), Seek (AU, NZ), Wantedly and Green (JP) |
| Africa | Jobberman (NG), PNet (ZA), BrighterMonday (KE, UG) |
| Latin America | Computrabajo, Catho (BR), Bumeran |

On any board: read the full posting, apply the normal matching rules, apply with the stored profile or a plain form, log the portal name in the CSV. If the board needs a paid plan, an account the user does not have, or a CAPTCHA, stop that board for the run and log why.

## Indeed (and similar aggregators)

- Search by role and place on the country site, last 1-3 days, sorted by date (`fromage=1`, `sort=date`; remote `l=Remote`). Read result rows with a targeted selector (title, company, location, pay chip).
- Open each plausible job, read the full description, apply the normal rules.
- "Easily apply" uses the resume and answers stored in the logged-in profile; answer screening questions only from the profile or answer bank. Unknown question: stop and log `NEEDS_YOUR_INPUT`.
- "Apply on company site": follow to the employer ATS only if it is a plain form with no account.
- Never solve a Cloudflare/CAPTCHA check: stop that portal for the run and log it.
- Glassdoor and other aggregators: scan titles only; most applies forward to employer sites that need accounts.

## India: Naukri, Instahyre

- Naukri search: `https://www.naukri.com/<role>-jobs-in-<city>?experience=<years>&jobAge=1` (remote: `wfhType=2`). Don't call its search API (reCAPTCHA). Cards have no anchors and open the job in a new tab only on a real coordinate click; scrape cards via JS.
- Naukri apply: on a job page run `scripts/naukri_apply.js` via `javascript_tool` after setting `window.__PROFILE` from the profile. It clicks "Quick apply", answers the chatbot and stops on unknown questions; answer those by hand from the answer bank. Success = redirect to `/mnjuser/recommendedjobs` or the job listed on `/aurus/apply/historypage`. "Applied" button text is unreliable.
- Instahyre: search is skill-tag based with no posting dates; one-click apply shows a toast and then auto-advances to the next job: do not apply to the advanced job.

## Greenhouse, Lever, Ashby, Workable (plain-form ATS)

- **Feed scan, no browser:** `python3 -I <skill>/scripts/ats_feed_scan.py --kw "<title regex>" --loc "<location regex>" --days 2` lists matching roles posted in the last days on the public boards API of the built-in company list plus `$APPLY_JOBS_HOME/boards.txt` (`gh:slug`, `lv:slug`, `as:slug`). Add a company's slug when you see its careers page on one of these ATS.
- **Search:** `"<title>" <place> site:greenhouse.io OR site:ashbyhq.com OR site:jobs.lever.co` with `tbs=qdr:d`. In the browser Google throws a CAPTCHA quickly: then use the WebSearch tool with the same `site:` filters.
- **Greenhouse:** verify a job is open via `https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>?questions=true` (404 = closed; lists required questions). For an embedded form (`#grnhse_iframe`), read the iframe `for` and `token` params (return them separately, a full URL is blocked) and open `https://job-boards.greenhouse.io/embed/job_app?for=<b>&token=<j>`.
- **Upload:** `file_upload` the resume PDF (copied into the session scratchpad) on the file input. On Lever the hidden resume input is the ref right after the "Attach resume" link.
- **Form quirks:** `form_input` on react-select only types text, so click the field, type the option, press Return, screenshot to verify. Phone widgets: choose the correct country code and retype the number if a leading 0 appears. Greenhouse submit ends on `/confirmation`.
- **Sponsorship questions** (Lever often asks about US sponsorship even for roles elsewhere): answer truthfully from `work_authorization` and say the role location.

## Way 6: Boolean X-ray across ATS sites

Many employers post only on their ATS. Query as `site:<ats> (<titles>) (<locations>)`, one site at a time, with `tbs=qdr:d` (24 h) or `qdr:w` (week). Straight quotes only.

- Sites: `boards.greenhouse.io`, `job-boards.greenhouse.io`, `jobs.lever.co`, `jobs.ashbyhq.com`, `apply.workable.com`, `jobs.smartrecruiters.com`, `myworkdayjobs.com`, `jobs.jobvite.com`, `icims.com`, `bamboohr.com`, `applytojob.com`.
- Titles: the profile's `target_roles` joined with `OR`, each in quotes. Locations: `search.locations` and `remote_regions` joined with `OR`, plus "visa sponsorship" or "relocation" when `needs_visa_sponsorship_for` applies.
- Use the WebSearch tool with the same `site:` filter first (a browser Google search shows a CAPTCHA quickly: never solve it, stop this way for the run and log it). Open the posting, read the JD, apply on the ATS if it is a plain form (Greenhouse, Lever, Ashby, Workable, applytojob, BambooHR). Workday, iCIMS and Jobvite need accounts: `NEEDS_YOUR_INPUT`.
- Run the four plain-form sites with `qdr:d` every run; the others once a week with `qdr:w`.

## SmartRecruiters

- The site search ignores keyword and country. Use `scripts/sr_scan.py --kw "<regex>" --country <code> --companies A,B,C` (public per-company API). JD: `https://api.smartrecruiters.com/v1/companies/<company>/postings/<id>`.
- The form is in shadow DOM: text can be typed by coordinates, but the resume cannot be attached by the tools. Log `NEEDS_YOUR_INPUT` "attach resume" with the URL.

## Other employer sites

- **Workday:** needs a per-company account you must never create. List matching roles in the summary. If the user signs in and says "continue": `read_page` sees only the viewport (scroll and re-read), radio buttons are invisible to it (use `find` + coordinate clicks), dropdowns are buttons that open popups, and "Save and Continue" with empty fields lists every required field.
- **Small ATS** (careers-page.com, Zoho Recruit, BreezyHR, Teamtailor, Recruitee): usually plain forms; some have a CAPTCHA, in which case pre-fill and leave it for the user. Pay fields usually want number + currency + period.
- **Career pages to check:** employers the user names or that appear repeatedly in results for their occupation.

## Remote jobs

Run every run when `remote_regions` is set. Use the boards to DISCOVER roles, then apply on the employer's own ATS or careers page, never an aggregator link.

- **Sources:** LinkedIn remote filter (`f_WT=2`), `python3 -I <skill>/scripts/remote_scan.py --kw "<title regex>" --loc "<allowed region regex>" --days 3` (Remotive, RemoteOK, Working Nomads, We Work Remotely RSS; no login), `ats_feed_scan.py`, Wellfound (tech), and the remote filters of the regional boards.
- **How boards apply:** Remotive and Working Nomads redirect to the employer, no account. We Work Remotely and Remote OK need accounts: find the employer ATS from the job text. Himalayas needs a signup: search the company's own careers page instead.
- Vet each remote role for the region restriction ("US only", "EU only") against `remote_regions`, and for employment type (contractor-only vs employee).
- Confirm the posting is still listed before filling anything. Needs Workday, SuccessFactors or another account: log `NEEDS_YOUR_INPUT`, do not register.
- Not usable: sites that return Cloudflare/403 to scripts (do not bypass), and paid boards.
