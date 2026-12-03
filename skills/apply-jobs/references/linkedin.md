# LinkedIn

Works for any occupation and country. Read-only except Apply. Never message, connect, comment, follow companies or create job alerts (if alerts would help, list the companies in the summary and let the user create them).

## Reading LinkedIn (what works and what does not)

LinkedIn's AI search layout (`/jobs/search-results/`) has no `data-job-id`, no `/jobs/view/` anchors, and may silently drop `f_E` and `sortBy` or add filters (salary, location). It also breaks `document.querySelector('main')`. So:

- Do not depend on ID harvesting or card clicks through JS (`a.click()` and stale refs do not switch the selected job). Do not script LinkedIn's guest endpoints: they can be denied; do not retry or split them.
- After each page loads, check the filter chips and the final URL. Remove added filters, or re-open the plain `/jobs/search/?keywords=...&geoId=...` URL.
- **Locations:** use `geoId`, not `location=` (a bare country name can resolve to the wrong place). Find a place's `geoId` once: type the place into the Jobs location box, pick the suggestion, and read `geoId=` from the tab URL via `tabs_context_mcp`. Save the ids in `$APPLY_JOBS_HOME/boards-notes.md` for later runs. Remote adds `f_WT=2`; hybrid `f_WT=3`; onsite `f_WT=1`.
- List pages: take a screenshot, read titles and companies from `document.body.innerText` (tool output truncates near 700 characters, print it in slices), click a card by coordinates or `find` + click.
- Job pages: open `/jobs/view/<id>/` and read with `get_page_text` (source `<main>`). A job opened via a list or "More jobs" click renders the JD for `javascript_tool` (slice after "About the job" in 800-character steps).
- JS output containing raw URLs or query strings is BLOCKED. Read hostnames and paths only, and strip `[?&=]` from post text first.
- The classic list layout still allows an ID harvest: scroll the list 3-4 times, then collect `data-occludable-job-id` / `data-job-id` attributes. If it returns 0, you are on the AI layout; use the visible list. Check each ID with `tracker.py check` and open only new ones.
- "More jobs" / "Similar jobs" under a job is a strong source of near-identical roles. "Meet the hiring team": note the recruiter's company only.

## The ways (use all that apply, every run)

Dedupe every hit with `tracker.py check` and log each job considered. Report per way: results seen, new after de-dup, read in full, applied, needs input.

**Order:** Way 0 natural-language search -> Way 2 short-window searches (`r3600`, `r7200`) -> Way 5 For You feed -> Way 1 posts -> Way 3 company pages -> Way 4 Google X-ray -> Way 6 ATS X-ray (`portals.md`) -> Way 2 with `r86400` and the remaining keywords.

**Efficiency rules:**
1. Dedupe BEFORE reading: collect job IDs or company + title and run `tracker.py check` once for all; open only what is new.
2. Cheap filters on the card or post snippet first, full description last: stated experience (profile `min_posting_years`), location, `exclude_keywords`, `dealbreakers`, agency headline. Most rows die here; do not open them.
3. Batch tool calls (`browser_batch`) and slice output into 700-character pieces; never `get_page_text` a feed or list page.
4. Stop a result list when two scrolls add nothing new.
5. Log skips in one multi-row append, not one call per row.
6. A role reached from a post is found again through LinkedIn Jobs or the company careers page before any form is filled; do not fill a form reached only through a post link.

### Search terms come from the profile

- **Titles:** `search.target_roles` (plus `seniority` words). **Extra words:** `search.keywords`. **Skip words:** `search.exclude_keywords` as `NOT` terms.
- **Places:** each entry of `search.locations` with its `geoId`, and the remote regions.
- Build the strings below from these; never reuse examples from another occupation.

### Way 0: natural-language job search (run first)

- Type a plain sentence into the Jobs search bar (AI search), built from the profile: `Full-time <role 1> or <role 2>, onsite or hybrid or remote, in <place>, posted in the past 24 hours`. Run it once per place in `search.locations`, then once for remote regions. Add "with visa sponsorship" for countries in `needs_visa_sponsorship_for`.
- Keep the AI layout here. Check the chips: past 24 hours must be applied; remove added salary or location filters that were not asked for. Scroll the whole list and page through up to 4 pages.

### Way 1: posts (the hidden job market)

- Search bar Boolean: `"<role>" AND ("hiring" OR "looking for" OR "my team" OR "we are hiring")`. Enter, **Posts** tab, **Sort by -> Latest**, **Date posted -> Past 24 hours** (first run of a day also Past week).
- Run each role or keyword as its own search, first without a location (many posts name the city only in the text), then with the place names.
- Read the whole post (expand "...more") before judging it: requirements, location and the apply link are often at the bottom. Read posts with `javascript_tool`: `[...document.querySelectorAll('[role="listitem"]')].map(p=>p.innerText.replace(/\s+/g,' ').replace(/[?&=]/g,' ').slice(0,1200))`, one or two per call.
- **Classify each post.** Company in the poster's headline = employer recruiter or manager: keep. "Talent Acquisition at <staffing firm>" = agency: skip. Keep only posts naming a real company, a role and a location, or with a link. Skip staffing, "our client" with a hidden company, "email your resume to", roles failing the profile rules.
  - Link to `/jobs/view/<id>`: open, read, apply. Link to an ATS or careers page: open, read, apply if it is a plain form.
  - No link, or "DM me / comment / email": do NOT message, comment or email. Find the role on the careers page or LinkedIn Jobs and apply there; if not found, log `NEEDS_YOUR_INPUT` with company, role and why.
- Log each post considered with portal `LinkedIn post`.

### Way 2: Jobs tab, Boolean, Most recent, short windows

- Boolean in the job search bar: quotes for phrases, `OR`, `NOT`, parentheses, e.g. `("<role 1>" OR "<role 2>") NOT Intern NOT <skip word>`. One broad search plus a few narrow ones beats many single-keyword searches.
- Filters: **Sort by -> Most recent**, optionally **Under 10 applicants** (`f_EA=true`; early applications are more likely to be read), `f_TPR=r86400`.
- **Time hack:** edit the address bar `f_TPR=r86400` to `r3600` (last hour) or `r7200` (2 hours) and run those first. The AI layout may rewrite short windows back to 24 hours; clicking the "Easy Apply" and "Under 10 applicants" chips gives a short list of fresh roles.
- Run with and without `f_AL=true` (Easy Apply vs employer-site applies), and with seniority `f_E=` set and unset (titles are often mis-tagged).
- Paginate with `&start=25`, `&start=50`, `&start=75` (up to 4 pages per search).
- Other surfaces: Recommended `https://www.linkedin.com/jobs/collections/recommended/`, remote collection `https://www.linkedin.com/jobs/collections/remote-jobs/`, Saved/In Progress under `/jobs-tracker/`.

### Way 3: company-first (read-only)

- `https://www.linkedin.com/company/<slug>/jobs/?keywords=<role>` for employers the user names, employers that keep appearing in results, and the main employers of the occupation in the target places.
- People search for recruiters or hiring managers at target companies (look for the **#Hiring** badge and their Activity posts) has low yield; reduce each signal to company + role, then apply on the company's careers page or LinkedIn job.

### Way 4: Google X-ray of LinkedIn job pages

- `https://www.google.com/search?q=site:linkedin.com/jobs/view+"<role>"+"<place>"&tbs=qdr:d` (`qdr:d` = 24 hours, `qdr:w` = week). Read titles with `[...document.querySelectorAll('h3')]`, `find` the result link for the job ID, then open `linkedin.com/jobs/view/<id>/`.
- Google throws a CAPTCHA quickly: never solve it; stop this way for the run and log it. The WebSearch tool usually does not return linkedin.com job pages for `site:` queries, so do not rely on it here.

### Way 5: the For You feed (`https://www.linkedin.com/feed/foryou/`)

LinkedIn's own ranking surfaces hiring posts from people near the profile. Run it every run, after the searches.

- The feed scrolls inside `main#workspace`, not the window. Loop: click the "...more" buttons, store each `[role="listitem"]` text in a Map keyed by its first 160 characters, set `main#workspace`.scrollTop to its scrollHeight, wait 1.8 s. Keep each `javascript_tool` call to about 15 iterations (longer loops hit a 45-second timeout and freeze the tab); for more posts run the loop as a background async function with a `window.__done` flag and poll with short calls.
- Filter in JS: hiring words (`hiring|opening|looking for|apply|vacanc`), then role words built from `target_roles`/`keywords`, then a years regex against `min_posting_years`. Read the survivors in full.
- Print posts in slices and strip `[?&=]` and URLs. Resolve a `lnkd.in` link by opening it (the interstitial shows the target URL). A short `lnkd.in/p/...` link is a LinkedIn post, not a job.
- Then follow the Way 1 classification. An employer ATS reached only through the post link is not filled: log `NEEDS_YOUR_INPUT` with the URL, unless the role is found again through LinkedIn Jobs or the careers page.

## Easy Apply mechanics

1. Read the full description BEFORE opening Easy Apply. Hidden dealbreakers show only in form questions.
2. `find` the "Easy Apply to this job" button, click it, screenshot every step. Typical flow: Contact info -> Resume (leave the preselected one) -> optional "top choice" (leave unchecked) -> Additional Questions -> Review -> scroll, UNCHECK "Follow <company>", Submit.
3. Numeric fields (pay, notice period) take plain numbers; text such as "per year" or "Immediate" can show Invalid input.
4. Standing answers come from `profile.yml` and the answer bank (skill years from `skills`, pay, notice, experience, authorization). Unknown: `NEEDS_YOUR_INPUT`.
5. Confirm with "Application submitted" in the page text and the card label "Applied".
6. Escape on the modal opens "Save this application?": click **Discard**, never Save.
7. External "Apply" opens the employer page in a new tab. Follow only plain forms. Oracle Cloud and Workday pages that want an email code or account creation: `NEEDS_YOUR_INPUT`. A form with a CAPTCHA: pre-fill and leave it for the user; use `find` + click on custom dropdowns (they jump the page) and screenshot before choosing.

## Organising a run

- Do not run everything in one sequential thread. After setup and the login check, if the Agent tool is available, launch parallel sub-agents, each with its own tab and the rules above: A = LinkedIn Jobs (Way 2), B = LinkedIn posts and hiring people (Ways 1, 3), C = LinkedIn Recommended, similar and target-company jobs, D = regional boards, E = no-browser scripts and remote boards. The main agent does the Gmail/portal sweep and writes the summary.
- Without Agent, run in order of yield: scripts (E), LinkedIn Jobs, posts, Recommended, regional boards. Keep the sweep short.
- Parallel runs work if each agent runs `tracker.py check "<company>"` right before submitting and appends with a single `echo`.
