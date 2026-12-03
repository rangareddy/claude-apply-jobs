# LinkedIn

Read-only except Apply. Never message, connect, comment, follow companies or create job alerts (standing config: if alerts would help, list the companies in the summary and let the user create them).

## Reading LinkedIn (what works and what does not)

LinkedIn's AI search layout (`/jobs/search-results/`) has no `data-job-id`, no `/jobs/view/` anchors, and silently drops `f_E` and `sortBy` or adds filters (salary, location). It also breaks `document.querySelector('main')`. So:

- Do not depend on ID harvesting or card clicks through JS (`a.click()` and stale `ref`s do not switch the selected job). Do not script LinkedIn's guest endpoints: the classifier denies them ("Unauthorized Access"); do not retry or split them.
- After each page loads, check the filter chips and the final URL. Remove added filters, or re-open the plain `/jobs/search/?keywords=...&geoId=...` URL.
- Use `geoId`, not `location=` (`location=India` resolved to Singapore). Bengaluru 105214831, India 102713980, UAE 104305776, Singapore 102454443, Malaysia 106808692. Remote adds `f_WT=2`.
- List pages: take a screenshot, read titles and companies from `document.body.innerText` (tool output truncates near 700 characters, print it in slices), click a card by coordinates or `find` + click.
- Job pages: open `/jobs/view/<id>/` and read with `get_page_text` (source `<main>`). `document.body.innerText` returns nothing for the JD on a direct load, and printing `location.search` is BLOCKED. A job opened via a list or "More jobs" click does render the JD for `javascript_tool` (slice after "About the job" in 800-character steps).
- The classic list layout still allows an ID harvest: scroll the list 3-4 times, then `JSON.stringify([...new Set([...document.querySelectorAll('[data-occludable-job-id],[data-job-id]')].map(e=>e.getAttribute('data-occludable-job-id')||e.getAttribute('data-job-id')).filter(Boolean))])`. If it returns 0, you are on the AI layout; use the visible list. Grep `applications.csv` for each ID, then open the rest directly.
- JS output containing raw URLs or query strings is BLOCKED. Read hostnames and paths only, and strip `[?&=]` from post text first.
- "More jobs" / "Similar jobs" under a job is a strong source of near-identical roles; click them with `find` + `scroll_to` + click. "Meet the hiring team": note the recruiter's company only.

## The four ways (use all, every run)

Dedupe every hit against `applications.csv` and log each job considered. Report per way: results seen, new after de-dup, read in full, applied, needs input.

**Order (updated 2026-12-02):** Way 0 natural-language search -> Way 2 time-hack searches (`r3600`, `r7200`) -> Way 5 For You feed -> Way 1 posts -> Way 3 company pages and #Hiring people -> Way 4 Google X-ray of LinkedIn jobs -> Way 6 ATS Boolean X-ray (portals.md) -> Way 2 with `r86400` and the remaining keywords. The jobs sheet (portals.md, "Public job sheets") feeds company + title lookups only.

**Efficiency rules (apply to every way):**
1. Dedupe BEFORE reading: take job IDs, or company + title, from the list and grep `applications.csv` once for all of them; open only what is new.
2. Cheap filters on the card or post snippet first, full JD last: stated years (minimum from `profile.yml`, SKILL.md step 0), location, Azure/Snowflake/ML/contract words, agency headline. Most rows die here; do not open them.
3. Batch tool calls (`browser_batch`) and slice output into 700-character pieces; never `get_page_text` a feed or list page.
4. One search per keyword is cheaper than reading everything twice: stop a result list when two scrolls add nothing new, not at a fixed count.
5. Log skips in one multi-row append, not one call per row.
6. A role reached from a post or sheet is found again through LinkedIn Jobs or the company careers page before any form is filled (SKILL.md hard rules); do not fill a form that you reached only through a post link.

### Way 0: natural-language job search (run first)

- Type a plain-English sentence into the LinkedIn Jobs search bar (AI search): `Full-time Senior Data Engineer or Data Architect or Data Engineer or Hadoop Developer, on-site or hybrid or remote, posted in the past 24 hours`.
- Run it once for Bengaluru/India, then variants: `... remote in India ...`, `... in Dubai or Abu Dhabi, UAE, with visa sponsorship ...`, `... in Singapore with visa sponsorship ...`, `... in Malaysia with visa sponsorship ...`, `Remote Data Engineer in UAE, Singapore or Malaysia with visa sponsorship, posted in the past 24 hours`.
- Keep the AI layout here. Check the chips: past 24 hours must be applied; remove added salary or location filters that were not asked for. Scroll the whole list and page through up to 4 pages.

### Way 1: user posts (the hidden job market)

- Search bar Boolean: `"Data Engineer" AND ("hiring" OR "looking for" OR "my team" OR "send resume")`. Enter, **Posts** tab, **Sort by -> Latest**, **Date posted -> Past 24 hours** (first run of a day also Past week).
- URL form: `https://www.linkedin.com/search/results/content/?keywords=<boolean, URL-encoded>&datePosted="past-24h"&sortBy="date_posted"`.
- Keywords, **each run as its own search** with the hiring prompt above (never merged into one query): `"Databricks Engineer"`, `"Data Engineer"`, `"Data Engineering"`, `"Bigdata"`, `"Big Data"`, `"Apache Spark"`, `"Apache Iceberg"`, `"Apache Hudi"`, `"Lead Data Engineer"`, `"Senior Data Engineer"`, `"Data Architect"`, `"Data Platform"`, `"Hadoop Developer"`, `"PySpark"`, `"Lakehouse"`.
- Run each keyword without a location first (many posts name the city only in the text or image), then add `AND ("Bangalore" OR "Bengaluru" OR "remote")` for keywords that returned a lot of noise. Gulf/SEA variants: the main keywords `AND ("Dubai" OR "UAE" OR "Singapore" OR "Malaysia")`, and with `"visa sponsorship"`.
- Read the whole post (expand "...more") before judging it: experience, location and the apply link are often at the bottom.
- The posts pass is mandatory and equal in weight to the Jobs page (many roles are announced only in posts). Do it before the Jobs-page pass.
- No search cap and no early stop: run every keyword above. Scroll each result list at least 5 times (until no new posts load, click "Load more" if shown). The `network=` filter is dropped and there is much agency/C2C noise, so filter while reading.
- Read posts with `javascript_tool`: `[...document.querySelectorAll('[role="listitem"]')].map(p=>p.innerText.replace(/\s+/g,' ').replace(/[?&=]/g,' ').slice(0,1200))` (output truncates, so print one or two posts per call).
- **Classify each post.** Pull its links (`post.querySelectorAll('a')`, hostname and path only) and the author's header:
  - Company in the headline = employer recruiter or manager: keep. "Talent Acquisition at <staffing firm>" = agency: skip.
  - Keep only posts naming a real company, a role and a location, or with a link.
  - Skip staffing, bench-sales, C2C, "email your resume to", "our client" with a hidden company, roles with a stated minimum under your minimum total experience (SKILL.md matching step 0), US-only or EU-only.
  - Link to `/jobs/view/<id>`: open, read the JD, apply (Easy Apply, or the employer page).
  - Link to an ATS or careers page (Greenhouse, Lever, Ashby, Workable): open, read, apply if it is a plain form.
  - No link, or "DM me / comment / email": do NOT message, comment or email. Find the role on the company's careers page or LinkedIn Jobs and apply there. If not found, log `NEEDS_YOUR_INPUT` with company, role and why (email-only or DM-only).
- Log each post considered with portal `LinkedIn post` (or `LinkedIn post -> careers page`), noting the poster's company only.

### Way 2: Jobs tab, Boolean, Most recent, Under 10 applicants, short windows

- Boolean in the job search bar: quotes for phrases, `OR`, `NOT`, parentheses. One broad search plus a few narrow ones beats 12 single-keyword searches:
  - `"Data Engineer" OR "Data Architect" OR "Data Platform Engineer"`
  - `("Lead" OR "Senior" OR "Staff" OR "Principal") AND "Data Engineer"`
  - add `NOT Intern NOT Junior NOT Azure NOT Snowflake NOT Palantir NOT Contract`
- Keyword set when running singly: `data engineer`, `lead data engineer`, `senior data engineer`, `staff data engineer`, `principal data engineer`, `data architect`, `data platform engineer`, `big data engineer`, `spark engineer`, `lakehouse OR iceberg OR hudi`, `databricks engineer`, `data platform architect`. Bengaluru gets all of them; remote and Gulf/SEA use the 6 best.
- Filters: **Sort by -> Most recent**, **Under 10 applicants** (`f_EA=true`, confirm in the chips; early applications are far more likely to be read), `f_TPR=r86400`.
- **Time hack:** after Past 24 hours, edit the address bar `f_TPR=r86400` to `r3600` (last hour) or `r7200` (last 2 hours). Run these first, then `r86400`. The AI layout may rewrite short windows back to 24 hours but keeps `f_AL=true` and `f_EA=true`; clicking the "Easy Apply" and "Under 10 applicants" chips gives a short list (about 8) of fresh roles.
- Run with and without `f_AL=true` (Easy Apply vs company-site applies), and seniority both as `f_E=4,5,6` and with no `f_E` (Lead/Architect roles are often tagged Director or unset).
- Paginate with `&start=25`, `&start=50`, `&start=75` (up to 4 pages per search) instead of stopping at page one.
- Other surfaces: Recommended `https://www.linkedin.com/jobs/collections/recommended/` and "Top job picks"; remote collection `https://www.linkedin.com/jobs/collections/remote-jobs/`; existing alerts and Saved/In Progress under `/jobs-tracker/`.

### Way 3: company-first and people search (read-only)

- Company jobs: `https://www.linkedin.com/company/<slug>/jobs/?keywords=data`. Target companies: Databricks, competitors of your current employer and vendors in your stack, Confluent, Atlassian, Uber, Walmart, Flipkart, PhonePe, Razorpay, Swiggy, Zomato, CRED, Dream11, Myntra, Intuit, Adobe, Salesforce, ThoughtSpot, Nutanix, Rubrik, Cloudera, Snowflake and similar product companies.
- People: search `Technical Recruiter`, `Talent Acquisition`, `Engineering Manager`, `Data Engineering Manager` -> **People** -> **Current company** = target, **Locations** = Bengaluru/India. Look for the purple **#Hiring** badge and open the **Activity** tab for posts about open roles. Reduce each signal to company + role, then apply on the company's own careers page or LinkedIn job. Yield is low: people search mostly returns managers without an open role.

### Way 4: Google X-ray of LinkedIn job pages

- `https://www.google.com/search?q=site:linkedin.com/jobs/view+"Lead Data Engineer"+"Bengaluru"&tbs=qdr:d` (`qdr:d` = 24 hours, `qdr:w` = week). Titles: Lead/Senior/Staff/Principal Data Engineer, Data Architect, Data Platform; locations: Bengaluru, Bangalore, India remote; Gulf/SEA with "visa sponsorship".
- Read titles with `[...document.querySelectorAll('h3')]`, `find` the result link for the job ID, then open `linkedin.com/jobs/view/<id>/` with `get_page_text`. It found roles the LinkedIn list had not shown (Shuru's remote Lead Data Engineer).
- Google throws a CAPTCHA quickly: never solve it; stop this way for the run and log it. The WebSearch tool does not return linkedin.com results for `site:linkedin.com/jobs/view` (tested 2026-11-18), so do not use it here.

### Way 5: the For You feed (`https://www.linkedin.com/feed/foryou/`)

LinkedIn's own ranking surfaces many hiring posts from people near the candidate's profile. Run it every run, after the searches.

- The feed scrolls inside `main#workspace`, not the window. Loop: click the "...more" buttons, store each `[role="listitem"]` text in a Map keyed by its first 160 characters (strip ages and reaction counts), set `main#workspace`.scrollTop to its scrollHeight, wait 1.8 s.
- Keep each `javascript_tool` call to about 15 iterations: a 20+ iteration loop hit the 45-second CDP timeout and froze the tab. For more posts run the loop as a background async function (`window.__done` flag) and poll with short calls. A reload does not load more posts; a fresh visit later does.
- Filter in JS: hiring words (`hiring|opening|looking for|apply|vacanc`), data words (`data (engineer|architect|platform)|databricks|spark|big ?data|hadoop|iceberg|hudi|lakehouse|kafka`), and a years regex that passes a stated 8-16. Yield on 2026-11-29: 136 posts, 22 hiring-data posts, 3 passing 8+. Read those 3 in full; look at the other hiring-data ones only for "no years stated" (log them, do not apply).
- Print posts in slices and strip `[?&=]` and URLs (output with raw URLs is BLOCKED). Resolve a `lnkd.in` link by opening it: the interstitial page shows the target URL (read-only). A short `lnkd.in/p/...` link is a LinkedIn post, not a job.
- Then follow the Way 1 classification: a company recruiter with a real role is kept, agencies and "our client" posts are skipped, DM/email-only posts are logged. Search LinkedIn Jobs for company + title (`/jobs/search/?keywords=<company>+<title>&geoId=102713980`, or `f_C=<company id>`) and apply there if it has Easy Apply. An employer ATS reached only through the post link is not filled: log `NEEDS_YOUR_INPUT` with the URL, and if the user pastes that URL in chat it becomes theirs to authorise.
- Typical outcome: most feed jobs are at Workday/SuccessFactors/Oracle employers (Adobe, Walmart, Carelon, Cargill, Emirates) that need an account, or at agencies; the value of this way is the lead list in the summary.

## Easy Apply mechanics

1. Read the full description BEFORE opening Easy Apply. Hidden dealbreakers show only in form questions.
2. `find` the "Easy Apply to this job" button, click it, screenshot every step. Typical flow: Contact info -> Resume (leave the preselected one) -> optional "top choice" (leave unchecked) -> Additional Questions -> Review -> scroll, UNCHECK "Follow <company>", Submit. Some jobs show one page.
3. Numeric fields (current salary, notice period) take plain numbers (e.g. 0 for notice); text such as "LPA" or "Immediate" shows Invalid input.
4. Standing answers come from `profile.yml` and the answer bank (skill years, current and expected CTC, notice, total experience). Background-check consent is answer bank 7.13 = Yes.
5. Confirm with "Application submitted" in the page text and the card label "Applied".
6. Escape on the modal opens "Save this application?": click **Discard**, never Save.
7. External "Apply" opens the employer page in a new tab. Follow only plain forms. Uber (Oracle Cloud) wants email, terms and a code (account creation): `NEEDS_YOUR_INPUT`. Zoho Recruit is a plain form but has a CAPTCHA: pre-fill and leave it for the user; use `find` + click on custom dropdowns (they jump the page) and screenshot before choosing.

## Organising a run

- Do not run everything in one sequential thread: earlier runs spent their budget on setup and the sweep and stopped after one page of one search. After setup and the login check, if the Agent tool is available, launch parallel sub-agents, each with its own tab and these rules:
  - A: LinkedIn Jobs (Way 2)
  - B: LinkedIn posts and hiring people (Ways 1 and 3)
  - C: LinkedIn Recommended, similar and target-company jobs
  - D: Naukri and Instahyre
  - E: no-browser scripts (`ats_feed_scan.py 2`, `remote_scan.py`, `sr_scan.py 2`) and the remote boards
  The main agent does the Gmail/portal sweep and writes the summary.
- Without Agent, run in order of yield: scripts (E), LinkedIn Jobs, posts, Recommended, Naukri/Instahyre. Keep the sweep short (it only feeds the exclusion list).
- Parallel runs work if each agent greps `applications.csv` for the company right before submitting and appends with a single `echo`. No duplicates occurred in the 2026-11-05 run.
