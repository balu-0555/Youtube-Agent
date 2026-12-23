import os,sys,re,json,io,csv,statistics,requests,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime,timezone,timedelta
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
sys.path.insert(0,'vendor/youtube-niche')
from youtube_niche.topics import dedupe_topics,topic_tokens
from youtube_niche.score import opportunity_score
from youtube_niche.util import saturating
from youtube_niche.config import Weights
categories={
'Camera tricks':'camera lens zoom photo photograph photography photographer lighthouse telephoto perspective parallax optical',
'Visual puzzles':'illusion brain perception puzzle longer trick bar optical eyes ponzo',
'Space and sky':'astronomy supermoon moon lunar star space orbit meteor geminids ursids sun nasa eclipse sky atlas solstice aurora asteroid',
'Everyday engineering':'engineering traffic engine bridge power electricity satellite battery airplane train railway energy rocket spacex technology',
'Maps and history':'map border geography country history empire continent island ocean earthquake volcano',
'Body science':'body sleep heart lungs skeleton anatomy blood muscle organ bone'}
bins={k:topic_tokens(v) for k,v in categories.items()}
def niche(title):
    if re.search(r'\b(vs|versus|nba|nhl|score|fc)\b',title,re.I):return 'Other'
    terms=topic_tokens(title)
    k=max(bins,key=lambda c:len(bins[c]&terms))
    return k if bins[k]&terms else 'Other'
seeds=['Supermoon','Moon illusion','Lunar eclipse','Ursids','Ponzo illusion','Optical illusion','Winter solstice','Forced perspective','Traffic wave','Aurora','Perspective distortion (photography)','Geminids']
def fetch(url):
    r=requests.get(url,timeout=10,headers={'User-Agent':'SecondLookResearch/1.0 (local editorial research)'})
    r.raise_for_status()
    return r
def feed(region):
    try:
        data=ET.fromstring(fetch('https://trends.google.com/trending/rss?geo='+region).content)
        return [dict(country=region,topic=item.findtext('title'),published=item.findtext('pubDate'),category=niche(item.findtext('title'))) for item in data.findall('.//item') if item.findtext('title')]
    except Exception:return []
def scan(extra=''):
    end=datetime.now(timezone.utc).date()-timedelta(days=2)
    begin=end-timedelta(days=13)
    def metric(name):
        slug=quote(name.replace(' ','_'),safe='')
        url=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{slug}/daily/{begin:%Y%m%d}00/{end:%Y%m%d}00'
        try:
            vals=[o['views'] for o in fetch(url).json()['items']]
            if len(vals)!=14:return
            before=sum(vals[:7]);now=sum(vals[7:])
            change=round(100*(now/before-1),1) if before else None
            score=opportunity_score(dict(volume=saturating(now,2000),trends=saturating(now/max(before,1),1.5)),Weights())['demand']
            return dict(topic=name,category=niche(name),views=now,prior=before,change=change,interest=round(score*100),url=url)
        except Exception:return
    countries=['US','GB','IN','AU','CA']
    with ThreadPoolExecutor(4) as pool:
        regions=list(pool.map(feed,countries))
        raw=list(pool.map(metric,dedupe_topics(seeds+[v.strip() for v in extra.split(',') if v.strip()])[:20]))
    ranked=sorted(filter(None,raw),key=lambda o:o['interest'],reverse=True)
    live=[v for region in regions for v in region]
    return dict(begin=str(begin),end=str(end),checked=datetime.now(timezone.utc).isoformat(),topics=ranked,trending=live,missing=[c for c,r in zip(countries,regions) if not r])
def number(s):
    try:return float(str(s).replace(',','').replace('%','').strip())
    except ValueError:return 0.
def channel(data):
    table=csv.DictReader(io.StringIO(data.lstrip('\ufeff')))
    fields=table.fieldnames or []
    title=next((s for s in ['Video title','Title','Video','title'] if s in fields),None)
    if not title or 'Views' not in fields:raise ValueError('Use an English YouTube Studio video table with Video title and Views.')
    by={}
    for r in table:
        name=(r.get(title) or '').strip()
        if not name or name.lower()=='total' or r.get('Content')=='Total':continue
        group=(r.get('Niche') or '').strip() or niche(name)
        kind=r.get('Content type') or r.get('Format') or 'All uploads'
        count=number(r.get('Views'))
        if count<=0:continue
        pct=r.get('Average percentage viewed (%)') or r.get('Average percentage viewed')
        by.setdefault((kind,group),[]).append((name,count,number(r.get('Watch time (hours)')),number(pct) if pct else None,number(r.get('Subscribers') or r.get('Subscribers gained'))))
    results=[]
    for (kind,category),items in by.items():
        pct=[i for i in items if i[3] is not None]
        views=sum(i[1] for i in items)
        results.append(dict(category=category,format=kind,videos=len(items),views=int(views),typical=round(statistics.median(i[1] for i in items)),hours=round(sum(i[2] for i in items),1) if 'Watch time (hours)' in fields else None,retention=round(sum(i[1]*i[3] for i in pct)/sum(i[1] for i in pct),1) if pct else None,subs=round(1000*sum(i[4] for i in items)/views,2) if ('Subscribers' in fields or 'Subscribers gained' in fields) else None,top=max(items,key=lambda i:i[1])[0]))
    if not results:raise ValueError('No videos with views were found.')
    return sorted(results,key=lambda x:(x['format'],-x['typical']))
def register(app):
    from flask import request,jsonify
    @app.post('/niches')
    def niches():
        if 'file' in request.files:return jsonify(channel(request.files['file'].read(8_000_000).decode('utf-8-sig')))
        data=scan(request.json.get('extra','')[:350])
        if not data['topics'] and not data['trending']:raise ValueError('Feeds unavailable. Try again later.')
        return jsonify(data)
    @app.post('/yt-scan')
    def yt_scan():
        key=request.headers.get('X-YT-Key') or os.getenv('YOUTUBE_API_KEY')
        if not key:raise ValueError('Enter a YouTube Data API key or use the key-free sources below.')
        return jsonify(youtube_scan(key,request.json.get('handle','').strip()[:80],request.json.get('region','US')[:2]))
    @app.get('/snapshot')
    def snapshot():return jsonify(json.loads(Path('MoonCut/trends.json').read_text()))
if __name__=='__main__':
    data=scan()
    Path('MoonCut/trends.json').write_text(json.dumps(data,indent=2))
    print([(x['topic'],x['change'],x['interest']) for x in data['topics']])
    print([(x['country'],x['topic']) for x in data['trending'] if x['category']!='Other'],len(data['trending']))
def youtube_scan(key,handle,region):
    def yt(route,**params):
        r=requests.get('https://www.googleapis.com/youtube/v3/'+route,params=params,headers={'X-Goog-Api-Key':key},timeout=20)
        if not r.ok:raise ValueError('YouTube rejected this lookup. Check API access, category, quota or handle.')
        return r.json()['items']
    if handle:
        channels=yt('channels',part='contentDetails',forHandle=handle.lstrip('@'))
        if not channels:raise ValueError('No public channel matched that handle.')
        playlist=channels[0]['contentDetails']['relatedPlaylists']['uploads']
        ids=[x['contentDetails']['videoId'] for x in yt('playlistItems',part='contentDetails',playlistId=playlist,maxResults=50)]
        if not ids:raise ValueError('No recent public uploads were returned.')
        items=yt('videos',part='snippet,statistics',id=','.join(ids))
    else:
        items=yt('videos',part='snippet,statistics',chart='mostPopular',regionCode=region,videoCategoryId='28',maxResults=50)
    rows=[]
    for x in items:
        s=x['snippet'];views=int(x['statistics'].get('viewCount',0))
        days=max(1,(datetime.now(timezone.utc)-datetime.fromisoformat(s['publishedAt'].replace('Z','+00:00'))).total_seconds()/86400)
        rows.append(dict(topic=s['title'],category=niche(s['title']),views=views,daily=round(views/days),url='https://www.youtube.com/watch?v='+x['id']))
    return sorted(rows,key=lambda o:-o['daily'])
