from pathlib import Path
import json,re,math
home=Path('Floor13')
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
styles={'Natural':(1,0,1),'Confiding':(.97,-.5,.95),'Urgent':(1.07,.65,1.04),'Hushed':(.96,-.75,.85),'Stunned':(.93,.35,.96)}
def load():return read(home/'room.json')
def check(q):
    if not isinstance(q,dict) or not isinstance(q.get('scenes'),list) or len(q['scenes'])!=17:raise ValueError('Keep the 17 storyboard shots')
    if not isinstance(q.get('memory'),str) or len(q['memory'])>12000:raise ValueError('Check memory length')
    for i,row in enumerate(q['scenes']):
        if not isinstance(row,dict) or row.get('style') not in styles:raise ValueError('Unknown direction')
        for key,lo,hi in [('pause',3.7 if i==9 else .25,5),('pace',.86,1.15)]:
            if type(row.get(key)) not in (float,int) or not lo<=row[key]<=hi:raise ValueError(f'Shot {i+1} needs {key} between {lo} and {hi}')
        if not isinstance(row.get('text'),str) or not 1<=len(row['text'].strip())<=160:raise ValueError(f'Check text in shot {i+1}')
    if type(q.get('foley')) not in (int,float) or not 0<=q['foley']<=1.5:raise ValueError('Check effects level')
    a=[v['text'].lower() for v in q['scenes']]
    rules=[
    ('Alex attributes the impossible floor to Maya',r'sister.*(said|told|says|said).*thirteenth',0),
    ('Missing poster matches three years',r'three years',1),
    ('Top floor agrees with the directory',r'\b(twelve|twelfth|12)\b',2),
    ('Roof is directly above Alex',r'roof',3),
    ('Maya sees evidence for thirteen',r'(sign|display|panel).*thirteen',4),
    ('Lift descends from 13 to 12',r'thirteen.*twelve',6),
    ('Childhood code matches sound cues',r'three.*two',8),
    ('Alex taps the lift before the reply',r'(lift|doors|elevator)',9),
    ('A knock comes back',r'(knock|tap).*back',10),
    ('Coat and scar match the portrait',r'yellow.*scar',12),
    ('Cliffhanger keeps Maya upstairs',r'still.*thirteen',16)]
    return [f'Shot {i+1} · {name}' for name,pattern,i in rules if not re.search(pattern,a[i])]
def direct(q,cfg):
    problems=check(cfg)
    if problems:raise ValueError(' / '.join(problems))
    for i,row in enumerate(cfg['scenes']):
        k=str(i); text=row['text'].strip()
        original=q['delivery'][k]
        if text!=q['lines'][i]:
            parts=re.split(r'(?<=[.!?])\s+',text)
            original=[(part,1,[0,.5,1] if part.endswith('?') else [0,.3,-.4],1,.36 if j<len(parts)-1 else 0) for j,part in enumerate(parts)]
        speed,pitch,gain=styles[row['style']]
        q['delivery'][k]=[(words,pace*speed*row['pace'],[x+pitch for x in curve],level*gain,tail) for words,pace,curve,level,tail in original]
        q['pauses'][k]=row['pause']
        q['lines'][i]=text
    q['script']='\n'.join(q['lines'])
    q['title']='Floor 13 | Part 1 - The Call (Earshot mix)'
    q['room']=cfg

