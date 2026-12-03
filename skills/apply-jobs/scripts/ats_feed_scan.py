# Scans public Greenhouse / Lever / Ashby job feeds (no browser, no login) for roles posted in the last N days.
# Usage: python3 -I ats_feed_scan.py --kw "<title regex>" --loc "<location regex>" [--days 2]
#   e.g. --kw "nurse|midwife" --loc "london|united kingdom|remote"   (case-insensitive; match the job title / location)
# Boards: the built-in lists below plus optional $APPLY_JOBS_HOME/boards.txt, one "gh:slug", "lv:slug" or "as:slug" per line.
# Add a company's slug when you find its careers page on one of these ATS (the URL contains the slug).
import json,urllib.request,datetime,re,os,sys,argparse,concurrent.futures as cf
ap=argparse.ArgumentParser(); ap.add_argument('--kw',required=True); ap.add_argument('--loc',required=True); ap.add_argument('--days',type=int,default=2)
A=ap.parse_args()
KW=re.compile(A.kw,re.I); LOC=re.compile(A.loc,re.I)
CUT=datetime.datetime.utcnow()-datetime.timedelta(days=A.days)
GH="""cloudflare databricks smartsheet zetaglobal degreed earnin karat hackerrank sixfold rubrik confluent mongodb elastic twilio okta datadog dremio starburst clickhouse fivetran gitlab coinbase stripe airbnb dropbox pinterest lyft doordash instacart robinhood affirm chime brex rippling postman razorpaysoftwareprivatelimited phonepe groww cred sharechat inmobi zeta harness hashicorp newrelic sumologic thoughtspot uber atlassian intuit nutanix purestorage samsara toast gusto plaid figma notion asana airtable celonis anaplan mindtickle druva freshworks chargebee browserstack whatfix icertis innovaccer sigmoid tredence tigeranalytics fractal latentview mutinex phdata rearc launchpotato agoda grab gojek careem talabat deliveryhero n26 revolut wise klarna adyen spotify canva atlan hevodata tabular imply cribl redpanda""".split()
LV="""brillio-2 alimentiv-2 jumpcloud resilinc zeta paytm swiggy dream11 meesho cred upgrad nielsen kobie dunzo games24x7 lendingkart zepto sprinklr rapido spotify plaid palantir anyscale""".split()
AS="""span oneapp rearc outmarket ramp notion linear vercel supabase airbyte dbtlabs hex modal motherduck temporal posthog clickhouse lakefs cohere openai anthropic""".split()
for l in open(os.path.expanduser(os.environ.get("APPLY_JOBS_HOME","~/apply-jobs-data")+"/boards.txt")) if os.path.exists(os.path.expanduser(os.environ.get("APPLY_JOBS_HOME","~/apply-jobs-data")+"/boards.txt")) else []:
    k,_,v=l.strip().partition(':')
    {'gh':GH,'lv':LV,'as':AS}.get(k.lower(),[]).append(v)
def get(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20))
    except Exception: return None
def gh(b):
    d=get(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs"); out=[]
    for j in (d or {}).get('jobs',[]):
        t=j.get('first_published') or j.get('updated_at')
        dt=datetime.datetime.fromisoformat(t).astimezone(datetime.timezone.utc).replace(tzinfo=None)
        if dt>=CUT and KW.search(j['title']) and LOC.search(j['location']['name']):
            out.append(('GH',b,j['title'],j['location']['name'],t[:10],j['absolute_url']))
    return out
def lv(b):
    d=get(f"https://api.lever.co/v0/postings/{b}?mode=json"); out=[]
    for j in d or []:
        dt=datetime.datetime.utcfromtimestamp(j['createdAt']/1000)
        loc=j['categories'].get('location') or ''
        if dt>=CUT and KW.search(j['text']) and LOC.search(loc+' '+(j.get('workplaceType') or '')):
            out.append(('LV',b,j['text'],loc,str(dt.date()),j['hostedUrl']))
    return out
def ash(b):
    d=get(f"https://api.ashbyhq.com/posting-api/job-board/{b}"); out=[]
    for j in (d or {}).get('jobs',[]):
        t=j.get('publishedAt') or ''
        try: dt=datetime.datetime.fromisoformat(t.replace('Z','+00:00')).replace(tzinfo=None)
        except Exception: continue
        loc=(j.get('location') or '')+' '+str(j.get('isRemote'))
        if dt>=CUT and KW.search(j['title']) and LOC.search(loc.replace('True','remote').replace('False','')):
            out.append(('AS',b,j['title'],j.get('location'),t[:10],j['jobUrl']))
    return out
with cf.ThreadPoolExecutor(16) as ex:
    fs=[ex.submit(gh,b) for b in GH]+[ex.submit(lv,b) for b in LV]+[ex.submit(ash,b) for b in AS]
    for f in fs:
        for r in f.result(): print(' | '.join(map(str,r)))
