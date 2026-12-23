import re,csv,statistics,collections
from pathlib import Path
def posting():
    path=Path('audience-hours.csv')
    groups=collections.defaultdict(list)
    if path.exists():
        try:
            for r in csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()):
                h=int(r['hour_utc']);v=float(r['engagement_rate'])
                if 0<=h<24 and 0<=v<=100:groups[h].append(v)
        except (ValueError,KeyError,OSError):groups.clear()
    ranked=[(statistics.median(g),h,len(g)) for h,g in groups.items() if len(g)>=3]
    if len(ranked)>=2:
        v,h,n=max(ranked)
        return f'Try {h:02d}:00 UTC. Highest median engagement in your sample ({v:.1f}% across {n} posts at this hour).'
    return 'Test 16:00 UTC and 20:00 UTC on alternating releases. No reliable channel data yet.'
def notes(q):
    genre=q.get('genre','') or 'Fiction'
    tag=re.sub('[^a-zA-Z0-9]','',genre.title())[:26] or 'Fiction'
    hook=q.get('lines',[''])[0]
    return dict(caption=q.get('caption') or hook,hashtags='#OddHourStories #AnimatedStories #'+tag+(' #Shorts' if q.get('format')=='Short' else ''),posting=posting())
def save(d,q):
    n=notes(q)
    (d/'upload.txt').write_text(q['title']+'\n\n'+n['caption']+'\n\n'+n['hashtags']+'\n\nPosting suggestion\n'+n['posting'],encoding='utf8')

