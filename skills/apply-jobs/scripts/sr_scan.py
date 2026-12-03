# SmartRecruiters per-company scan. Usage: python3 -I sr_scan.py <days>
# The global postings API needs a company id (global /v1/postings returns 404); add company ids to `cos`.
import json,urllib.request,urllib.parse,datetime,re,sys
cos="WesternDigital BoschGroup SIXT ServiceNow Visa Freshworks Wipro Sapient Intuit McKinsey NielsenIQ Experian Equinix Autodesk Ubisoft Skechers Square Canva Deloitte2 LGElectronics Tieto2 EVERSANA1 AECOM2 Capgemini2 Infosys Hitachi Lowes Mastercard Bosch Adobe Netflix Cisco LinkedIn3 Publicis Nagarro AvalonBay Sanofi Philips Siemens ABInBev Eurofins Sandvik Kantar Medtronic Intel Zalando Wolterskluwer Palo-Alto-Networks Juniper Gartner Ness Mphasis Happiest-Minds Quest Elsevier IDEMIA Pfizer Walmart Target TaskUs Egis".split()
cut=(datetime.datetime.utcnow()-datetime.timedelta(days=int(sys.argv[1]))).strftime('%Y-%m-%d')
for c in cos:
    try:
        u=f"https://api.smartrecruiters.com/v1/companies/{c}/postings?limit=100&country=in&q="+urllib.parse.quote("data")
        d=json.load(urllib.request.urlopen(u,timeout=15))
    except Exception as e: continue
    for p in d.get('content',[]):
        if p['releasedDate'][:10]>=cut and re.search(r'data|spark|lakehouse|analytics|platform|architect',p['name'],re.I):
            print(p['releasedDate'][:10],c,'|',p['name'],'|',p['location'].get('city'),'|',p['id'])
