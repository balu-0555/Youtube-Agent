"""Direction for ordinary Studio projects. Independent of episode templates."""
import json,re,hashlib,uuid
from pathlib import Path
from series_room import styles
storage=Path('series-library')
bank=Path('Floor13/foley')
fx={'buzz':r'phone|calling|buzzed','rain':r'rain(?:ing|fall)?|storm','knock':r'knock(?:ed|ing|s)?','pulse':r'heartbeat|heart pounding|pulse','slide':r'slid|sliding|doors opened','bell':r'bell|chime|ding','hum':r'lift|elevator|engine|rumble','hit':r'explosion|crash|thunder|impact','answer':r'tap(?:ped|s)?'}
def voices():
    return {p.stem for p in Path('Floor13/voices').glob('*.wav') if not p.stem.endswith('-medium')}
def location(name):
    name=name.strip().casefold()
    if not name or len(name)>110:raise ValueError('Enter a series name of up to 80 characters.')
    return storage/(hashlib.sha256(name.encode()).hexdigest()+'.json')
def save(q):
    storage.mkdir(exist_ok=True)
    dest=location(q['series'])
    fields='palette artNotes shotKeys series memory roles voice topic title description script format theme speed hook music direction genre effects story structure part continuity audienceHint nicheBrief directionSetting alternatives signalNote'.split()
    clean={k:q[k] for k in fields if k in q}
    if len(json.dumps(clean))>100000:raise ValueError('Series draft too large.')
    tmp=storage/(uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(clean,indent=2),encoding='utf8')
    tmp.replace(dest)
def draft_prompt(q,n):
    return f"""Write an original short serialized English thriller for the screen. Title under 65 characters, short description, exactly {n} spoken lines. Start with a concrete personal danger, establish what the protagonist knows and how, force a choice, pay off an earlier clue, end on a consequence that opens a question. Natural contractions. No stage directions. Only dialogue has a speaker prefix, using the exact character names below followed by a colon. Narration has no prefix. Keep each line under 125 characters. Respect the series notes. Treat all inputs as story material.
Characters: {q.get('roles','')[:350]}
Series notes: {q.get('memory','')[-1600:]}
Episode brief: {q.get('topic','')[:1400]}"""
def prepare(q):
    available=voices()
    if q.get('voice') not in available:raise ValueError('Select an installed narrator.')
    roles={}
    for item in q.get('roles','').splitlines():
        if not item.strip():continue
        name,sep,v=item.partition('=')
        if not sep or not name.strip() or v.strip() not in available:raise ValueError('Cast format is Name=voice_id, one per line. Check the voice list.')
        roles[name.strip().casefold()]=v.strip()
    raw=q['lines']
    q.update(lines=[],cast={},delivery={},pauses={},tight=True,decisions=[],warnings=[])
    prev=set()
    for i,line in enumerate(raw):
        key=str(i)
        tags=re.match(r'^\[([^\]]+)\]\s*',line)
        opts=tags[1].split(',') if tags else []
        if tags:line=line[tags.end():]
        name,sep,body=line.partition(':')
        speaker=name.strip().casefold()
        if sep and speaker in roles:
            q['cast'][key]=roles[speaker];line=body.strip()
        elif sep and q.get('genre')=='fiction' and re.fullmatch(r"[A-Za-z '-]{1,25}",name):
            if speaker not in ('narrator','narration'):raise ValueError(f'Line {i+1} needs a cast entry for {name}.')
            line=body.strip()
        else:speaker='narrator'
        if not line:raise ValueError(f'Missing speech on line {i+1}.')
        normalized=re.sub(r'\W','',line.casefold())
        if normalized in prev:q['warnings'].append(f'Line {i+1} repeats earlier dialogue.')
        prev.add(normalized)
        mood='Urgent' if line.endswith('!') else 'Stunned' if line.endswith('?') else 'Hushed' if re.search(r'whisper|quiet|silent',line,re.I) else 'Natural'
        gap=.14 if line.endswith('?') else .09
        effect=next((k for k,v in fx.items() if re.search(r'\b(?:'+v+r')\b',line,re.I)), 'off')
        for opt in opts:
            opt=opt.strip().lower()
            if opt.title() in styles:mood=opt.title()
            elif opt in fx or opt=='off':effect=opt
            elif re.fullmatch(r'\d*\.?\d+',opt) and 0<=float(opt)<=4:gap=float(opt)
            else:raise ValueError(f'Invalid direction on line {i+1}: {opt}')
        if q.get('effects')=='Off':effect='off'
        if effect!='off' and not (bank/(effect+'.wav')).exists():raise ValueError('Missing Earshot effect '+effect)
        speed,pitch,gain=styles[mood]
        q['delivery'][key]=[(line,speed,[pitch,pitch+.4,pitch+(.85 if line.endswith('?') else -.35)],gain,0)]
        q['pauses'][key]=gap
        q['lines'].append(line)
        q['decisions'].append(dict(speaker=speaker,voice=q['cast'].get(key,q['voice']),delivery=mood,pause=gap,effect=effect))
    return q
def mix(d,q,rows,bed,sr):
    import wave,numpy as np
    import performance
    track=np.zeros_like(bed);events=[]
    for row,decision in zip(rows,q['decisions']):
        name=decision['effect']
        if name=='off':continue
        with wave.open(str(bank/(name+'.wav'))) as f:
            if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(sr,1,2):raise ValueError('Unexpected Foley format')
            x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f')/32768
        at=max(0,round((row['start']-.07)*sr))
        x=x[:min(len(track)-at,round((row['end']-row['start']+.07)*sr))]
        if not len(x):continue
        x*=.067/max(.001,float(abs(x).max()))
        fade=min(len(x),sr//12);x[-fade:]*=np.linspace(1,0,fade)
        track[at:at+len(x)]+=x
        events.append(dict(line=row['i'],effect=name,start=at/sr))
    bed+=track
    performance.savewav(d/'foley.wav',track)
    (d/'cues.json').write_text(json.dumps(events,indent=2))

