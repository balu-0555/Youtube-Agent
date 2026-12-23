import requests
from concurrent.futures import ThreadPoolExecutor
def check(t):
    url=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t}/daily/2026120700/2026122000'
    r=requests.get(url,headers={'User-Agent':'SecondLookStudio/2.0 (educational research)'},timeout=18)
    if r.ok:
        views=[a['views'] for a in r.json()['items']]
        print(t,views,sum(views[:7]),sum(views[7:]))
    else:print(t,r.status_code)
with ThreadPoolExecutor(3) as e:list(e.map(check,['Supermoon','Moon_illusion','Geminids','Winter_solstice','Full_moon','Ursids']))
