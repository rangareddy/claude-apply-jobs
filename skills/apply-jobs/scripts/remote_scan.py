#!/usr/bin/env python3
"""List remote data/engineering roles from Remotive and RemoteOK public APIs that mention India/worldwide/APAC.
Usage: python3 -I remote_scan.py [days]   (default 3)"""
import json, re, sys, time, urllib.request
days = int(sys.argv[1]) if len(sys.argv) > 1 else 3
cut = time.time() - days * 86400
title_re = re.compile(r'data|spark|lakehouse|analytics engineer|platform|architect|big ?data|etl', re.I)
bad_re = re.compile(r'scientist|analyst|designer|marketing|sales|support|recruit', re.I)
ok_loc = re.compile(r'india|worldwide|anywhere|global|apac|asia', re.I)
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25))
try:
    for j in get("https://remotive.com/api/remote-jobs?category=data&limit=100").get("jobs", []):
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
        if _ok(t) and re.search(r"anywhere|asia|india|apac", (x.findtext("region") or "") + (x.findtext("country") or ""), re.I):
            print("WWR |", t, "|", x.findtext("region"), "|", x.findtext("link"))
except Exception as e:
    print("wwr error:", str(e)[:80])
try:  # Himalayas has a real country filter; 'India' restriction or worldwide
    for q in ("data engineer", "data architect", "spark"):
        for j in get("https://himalayas.app/jobs/api/search?q=%s&country=IN&limit=20" % q.replace(" ", "%20")).get("jobs", []):
            if _ok(j.get("title")):
                print("HIMALAYAS |", j["title"], "|", j.get("companyName"), "|", ",".join(j.get("locationRestrictions") or ["worldwide"])[:40], "| needs Himalayas login to apply; find the employer's own ATS |", j.get("applicationLink", "").split("?")[0])
except Exception as e:
    print("himalayas error:", str(e)[:80])
try:  # Jobicy: geo filter accepts apac / anywhere
    for geo in ("apac", "anywhere"):
        for j in get("https://jobicy.com/api/v2/remote-jobs?count=50&tag=data&geo=%s" % geo).get("jobs", []):
            if _ok(j.get("jobTitle")):
                print("JOBICY |", j["jobTitle"], "|", j.get("companyName"), "|", j.get("jobGeo"), "|", j["url"])
except Exception as e:
    print("jobicy error:", str(e)[:80])
