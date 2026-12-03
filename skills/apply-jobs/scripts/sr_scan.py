# SmartRecruiters per-company scan (public API, no login).
# Usage: python3 -I sr_scan.py --kw "<title regex>" --country <2-letter code> --companies Co1,Co2 [--days 2]
# The global postings API needs a company identifier (the one in jobs.smartrecruiters.com/<Company>/...).
import json,urllib.request,urllib.parse,datetime,re,argparse
ap=argparse.ArgumentParser(); ap.add_argument('--kw',required=True); ap.add_argument('--country',required=True)
ap.add_argument('--companies',required=True); ap.add_argument('--days',type=int,default=2)
A=ap.parse_args()
cut=(datetime.datetime.utcnow()-datetime.timedelta(days=A.days)).strftime('%Y-%m-%d')
for c in A.companies.split(','):
    try:
        u=f"https://api.smartrecruiters.com/v1/companies/{c}/postings?limit=100&country={A.country.lower()}"
        d=json.load(urllib.request.urlopen(u,timeout=15))
    except Exception: continue
    for p in d.get('content',[]):
        if p['releasedDate'][:10]>=cut and re.search(A.kw,p['name'],re.I):
            print(p['releasedDate'][:10],c,'|',p['name'],'|',p['location'].get('city'),'|',p['id'])
