#!/usr/bin/env python3 -I
"""Tracker upkeep for $APPLY_JOBS_HOME/applications.csv (default ~/apply-jobs-data) and application_status.csv.

  tracker.py check <term>...   dedupe: each term (job id, URL fragment, company or title words)
                               is matched case-insensitively; prints matching rows (date,status,company,title)
  tracker.py open              compact list of live pipeline rows (APPLIED/VIEWED/INTERVIEW) and NEEDS_YOUR_INPUT
  tracker.py age [--write]     APPLIED rows older than 14 days -> NO_RESPONSE_14D (dry run unless --write; keeps .bak)
  tracker.py audit             column counts, same-URL rows with different status, APPLIED rows missing from status file
  tracker.py stats [days]      rows per status and portal for the last N days (default 7)
"""
import csv, os, shutil, sys, datetime as dt, collections

W = os.path.expanduser(os.environ.get("APPLY_JOBS_HOME", "~/apply-jobs-data"))
APP, ST = f"{W}/applications.csv", f"{W}/application_status.csv"
TODAY = dt.date.today()


def load(p):
    with open(p, newline="") as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def check(terms):
    _, rows = load(APP)
    for t in terms:
        n = norm(t)
        hit = [r for r in rows if n in norm(r[2] + r[3] + r[5])]
        print(f"## {t}: {len(hit)} row(s)")
        for r in hit[-6:]:
            print(f"  {r[0]} {r[7]:<17} {r[2][:30]} | {r[3][:50]}")


def open_rows():
    _, st = load(ST)
    for r in st:
        if r[5] in ("APPLIED", "VIEWED", "INTERVIEW", "OFFER"):
            print(f"{r[5]:<9} {r[3]} {r[0][:30]} | {r[1][:45]} ({r[2]})")
    _, rows = load(APP)
    need = [r for r in rows if r[7] == "NEEDS_YOUR_INPUT"
            and (TODAY - dt.date.fromisoformat(r[0])).days <= 14]
    print(f"\nNEEDS_YOUR_INPUT, last 14 days: {len(need)}")
    for r in need:
        print(f"  {r[0]} {r[2][:28]} | {r[3][:40]} | {r[8][:90]}")


def age(write):
    h, st = load(ST)
    ch = [r for r in st if r[5] == "APPLIED" and r[3]
          and (TODAY - dt.date.fromisoformat(r[3])).days > 14]
    for r in ch:
        print(f"{r[3]} {r[0]} | {r[1]}")
        if write:
            r[5], r[6], r[7] = "NO_RESPONSE_14D", TODAY.isoformat(), "aged by tracker.py (no reply in 14 days)"
    print(f"{len(ch)} row(s) {'updated' if write else 'would change (use --write)'}")
    if write and ch:
        shutil.copy(ST, ST + ".bak")
        with open(ST, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([h] + st)


def audit():
    h, rows = load(APP)
    print("bad column count:", sum(len(r) != len(h) for r in rows))
    by = collections.defaultdict(set)
    for r in rows:
        if r[5].startswith("http"):
            by[r[5]].add(r[7])
    print("same URL, conflicting status:", sum(len(v) > 1 and "APPLIED" in v for v in by.values()))
    _, st = load(ST)
    have = {norm(r[0])[:12] + norm(r[1])[:10] for r in st}
    miss = [r for r in rows if r[7] == "APPLIED" and norm(r[2])[:12] + norm(r[3])[:10] not in have]
    print("APPLIED missing from status file:", len(miss))
    for r in miss:
        print(f"  {r[0]} {r[2][:30]} | {r[3][:40]}")


def stats(days):
    _, rows = load(APP)
    rows = [r for r in rows if (TODAY - dt.date.fromisoformat(r[0])).days < days]
    print(f"last {days} days: {len(rows)} rows", dict(collections.Counter(r[7] for r in rows)))
    print("applied by portal:", dict(collections.Counter(r[1] for r in rows if r[7] == "APPLIED")))


if __name__ == "__main__":
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "check" and len(a) > 1: check(a[1:])
    elif cmd == "open": open_rows()
    elif cmd == "age": age("--write" in a)
    elif cmd == "audit": audit()
    elif cmd == "stats": stats(int(a[1]) if len(a) > 1 else 7)
    else: print(__doc__)
