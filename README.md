# apply-jobs

A Claude Code skill that runs a daily job-application routine: it searches LinkedIn, Naukri, Instahyre, Indeed, ATS boards (Greenhouse, Lever, Ashby, Workable) and remote boards, scores each posting against your resume, applies above your match threshold through Claude in Chrome, and tracks every application and its status.

**This repository contains no personal data.** Your resume, profile, answers and application history live in a private folder on your machine (`~/apply-jobs-data` by default, or `$APPLY_JOBS_HOME`) that the repo's `.gitignore` keeps out of git.

## Install

Requires [Claude Code](https://claude.com/claude-code), the Claude in Chrome extension, and Python 3.

```bash
git clone <this repo>
cd apply_jobs
./install.sh
```

`install.sh` copies the skill to `~/.claude/skills/apply-jobs` and creates the private data folder with empty templates.

## First run: you provide the input

1. Put your resume PDF in `~/apply-jobs-data/`.
2. In Claude Code run `/apply-jobs`.
3. If `profile.yml` is missing or incomplete, the skill stops and asks you for what it needs: contact details, experience, pay, notice period, target roles and locations, minimum experience in postings, stacks to skip, sponsorship needs, skill years, and optional demographics. It writes your answers to `profile.yml`. You can also edit the file by hand (see `skills/apply-jobs/templates/profile.yml`).
4. Questions it cannot answer from your data are logged as `NEEDS_YOUR_INPUT`; answer them and they go into `application_answers.md`.

## What it does each run

Login check, status sweep of earlier applications (Gmail and portals), replacement of rejected applications, then new applications, then a summary. It never creates accounts, types passwords, messages recruiters, or bypasses CAPTCHAs, and it never guesses an answer it does not have.

## Data folder

| File | Purpose |
|:--|:--|
| `profile.yml` | Your details and search rules |
| resume PDF | Your resume |
| `application_answers.md` | Reusable answers to form questions |
| `preferences.md`, `exclusions.md` | Dealbreakers; rejected or excluded companies |
| `applications.csv`, `application_status.csv` | Every job considered and the status of each application |
| `jobs/`, `logs/` | Saved postings and run summaries |

`scripts/tracker.py` keeps the CSVs tidy (`check`, `open`, `age`, `audit`, `stats`).

## Privacy

Do not commit the data folder. Before pushing a fork, run `git status` and confirm only `skills/`, `install.sh`, `README.md` and `.gitignore` are tracked.
