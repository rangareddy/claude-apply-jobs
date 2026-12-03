# claude-apply-jobs

A [Claude Code](https://claude.com/claude-code) skill that finds and applies to jobs for you, for **any occupation in any country**. It reads your resume, builds your profile with you, then runs a daily routine: search job boards, score each posting against your skills, apply above your match threshold through Claude in Chrome, and track every application and its status.

**This repository contains no personal data.** Your resume, profile, answers and application history live in a private folder on your machine (`~/apply-jobs-data` by default, or the folder in `$APPLY_JOBS_HOME`). The repo's `.gitignore` keeps that data out of git.

## Install

You need Claude Code, the Claude in Chrome extension (logged in to the job sites you use), and Python 3.

```bash
git clone https://github.com/rangareddy/claude-apply-jobs.git
cd claude-apply-jobs
./install.sh
```

`install.sh` copies the skill to `~/.claude/skills/apply-jobs` and creates the private data folder with empty templates.

## First run: the skill asks for your input

1. Open Claude Code and run `/apply-jobs`.
2. **Resume.** It asks for your resume (PDF or DOCX) and copies it into your data folder.
3. **Draft.** It reads the resume and drafts your profile: contact details, current role, years of experience, education, certifications, languages and a list of skills with estimated years.
4. **Confirm.** It shows you everything it drafted and asks you to confirm or correct it.
5. **Your input.** It then asks what a resume cannot say:
   - where you want to work (cities, countries, onsite/hybrid/remote), relocation and visa sponsorship needs;
   - which job titles, seniority, keywords and dealbreakers to use;
   - your pay expectations and notice period;
   - your skills, each with years of experience and a level from 1 to 5, which drives the match score;
   - optional demographic answers (you can choose "Prefer not to say").
6. **Job portals.** From a worldwide directory (boards for every country, occupation boards and remote boards) it proposes the portals that fit your locations and occupation. You remove, add and say which ones you have an account on. Each run searches exactly those portals with your roles and places.
7. **Final confirmation.** It prints the whole profile and applies nothing until you answer yes. If you edit your profile later, it asks again.

You can also edit `~/apply-jobs-data/profile.yml` by hand (see `skills/apply-jobs/templates/profile.yml`).

## Each run

Login check, status sweep of earlier applications (Gmail and portals), replacement of rejected applications, then new applications from LinkedIn, Indeed, boards for your countries, employer ATS boards and remote boards, then a summary. It never creates accounts, types passwords, messages recruiters, or bypasses CAPTCHAs, and it never guesses an answer it does not have: those become `NEEDS_YOUR_INPUT` items for you.

## Your data folder

| File | Purpose |
|:--|:--|
| `profile.yml` | Your details, search rules, skills and scores |
| resume file | Your resume |
| `application_answers.md` | Reusable answers to form questions |
| `preferences.md`, `exclusions.md` | Dealbreakers; rejected or excluded companies |
| `applications.csv`, `application_status.csv` | Every job considered and the status of each application |
| `jobs/`, `logs/` | Saved postings and run summaries |

`scripts/tracker.py` keeps the CSVs tidy (`check`, `open`, `age`, `audit`, `stats`).

## Privacy

Never commit the data folder. Before pushing a fork, run `git status` and confirm only `skills/`, `install.sh`, `README.md` and `.gitignore` are tracked.

## License

MIT, see [LICENSE](LICENSE).
