#!/usr/bin/env bash
# Installs the skill into ~/.claude/skills and creates an empty private data folder.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DATA="${APPLY_JOBS_HOME:-$HOME/apply-jobs-data}"
DEST="$HOME/.claude/skills/apply-jobs"
mkdir -p "$HOME/.claude/skills" "$DATA/jobs" "$DATA/logs"
rm -rf "$DEST" && cp -R "$HERE/skills/apply-jobs" "$DEST"
for f in profile.yml application_answers.md preferences.md exclusions.md; do
  [ -e "$DATA/$f" ] || cp "$DEST/templates/$f" "$DATA/$f"
done
[ -e "$DATA/applications.csv" ] || echo 'date,portal,company,title,location,url,skill_match_pct,status,notes' > "$DATA/applications.csv"
[ -e "$DATA/application_status.csv" ] || echo 'company,title,portal,applied_date,job_url,status,status_date,evidence' > "$DATA/application_status.csv"
echo "Skill installed: $DEST"
echo "Your private data folder: $DATA  (never commit it)"
echo "Next: put your resume (PDF or DOCX) in $DATA, then run /apply-jobs in Claude Code. It will ask for anything missing in profile.yml."
