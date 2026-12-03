#!/usr/bin/env python3
"""List remote roles from public remote-job APIs (Remotive, RemoteOK, Working Nomads, We Work Remotely) with no login.
Usage: python3 -I remote_scan.py --kw "<title regex>" --loc "<allowed location regex>" [--exclude "<title regex>"] [--days 3]
  e.g. --kw "designer|ux" --loc "worldwide|anywhere|europe|emea" --exclude "intern|junior"   (case-insensitive)"""
import json, re, sys, time, argparse, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("--kw", required=True); ap.add_argument("--loc", required=True)
ap.add_argument("--exclude", default=r"a^"); ap.add_argument("--days", type=int, default=3)
A = ap.parse_args()
cut = time.time() - A.days * 86400
title_re = re.compile(A.kw, re.I)
bad_re = re.compile(A.exclude, re.I)
ok_loc = re.compile(A.loc, re.I)
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25))
try:
    for j in get("https://remotive.com/api/remote-jobs?limit=300").get("jobs", []):
        ts = time.mktime(time.strptime(j["publication_date"][:19], "%Y-%m-%dT%H:%M:%S"))
        if ts >= cut and title_re.search(j["title"]) and not bad_re.search(j["title"]) and ok_loc.search(j.get("candidate_required_location", "")):
            print("REMOTIVE |", j["title"], "|", j["company_name"], "|", j["candidate_required_location"], "|", j["publication_date"][:10], "|", j["url"])
except Exception as e:
    print("remotive error:", str(e)[:80])
try:
    for j in get("https://remoteok.com/api")[1:]:
        if j.get("epoch", 0) >= cut and title_re.search(j.get("position", "")) and not bad_re.search(j.get("position", "")) and ok_loc.search(j.get("location", "") or "worldwide"):
            print("REMOTEOK |", j["position"], "|", j["company"], "|", j.get("location", ""), "|", time.strftime("%Y-%m-%d", time.localtime(j["epoch"])), "|", j["url"])
except Exception as e:
    print("remoteok error:", str(e)[:80])

# ---- Added 2026-11-23: more remote-first boards (public feeds only, no login) ----
import xml.etree.ElementTree as ET
def _ok(t): return title_re.search(t or "") and not bad_re.search(t or "")
try:
    for j in get("https://www.workingnomads.com/api/exposed_jobs/"):
        ts = time.mktime(time.strptime(j["pub_date"][:19], "%Y-%m-%dT%H:%M:%S")) if j.get("pub_date") else time.time()
        if ts >= cut and _ok(j.get("title")) and ok_loc.search(j.get("location", "") or "worldwide"):
            print("WORKINGNOMADS |", j["title"], "|", j.get("company_name", ""), "|", j.get("location", ""), "|", j["pub_date"][:10], "|", j["url"])
except Exception as e:
    print("workingnomads error:", str(e)[:80])
try:
    req = urllib.request.Request("https://weworkremotely.com/remote-jobs.rss", headers={"User-Agent": "Mozilla/5.0"})
    for x in ET.fromstring(urllib.request.urlopen(req, timeout=25).read()).findall(".//item"):
        t = x.findtext("title") or ""
        if _ok(t) and ok_loc.search((x.findtext("region") or "") + " " + (x.findtext("country") or "")):
            print("WWR |", t, "|", x.findtext("region"), "|", x.findtext("link"))
except Exception as e:
    print("wwr error:", str(e)[:80])
