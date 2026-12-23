import os,re,json,uuid,urllib.request,urllib.error
from studio import app,request,root,abort,jsonify,pool,status
from release_notes import notes
from scene_cut import tones
def gemini(q,prompt,fields):
    key=os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not key:raise ValueError('Set GEMINI_API_KEY and restart Studio, or choose Local.')
    schema=dict(type='OBJECT',properties={k:(dict(type='ARRAY',items=dict(type='STRING'),minItems=v,maxItems=v) if v else dict(type='STRING')) for k,v in fields.items()},required=list(fields))
    body=dict(contents=[dict(parts=[dict(text=prompt)])],generationConfig=dict(responseMimeType='application/json',responseSchema=schema))
    req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent',json.dumps(body).encode(),{'Content-Type':'application/json','x-goog-api-key':key})
    try:
        with urllib.request.urlopen(req,timeout=120) as r:
            value=json.loads(json.load(r)['candidates'][0]['content']['parts'][0]['text'])
        for k,n in fields.items():
            a=value[k] if n else [value[k]]
            if not isinstance(a,list) or len(a)!=(n or 1) or not all(isinstance(x,str) and x.strip() for x in a):raise ValueError()
        return value
    except urllib.error.HTTPError as e:raise ValueError(f'Gemini returned {e.code}. Check access or free quota. Switch to Local to retry.') from None
    except Exception:raise ValueError('Gemini response unavailable or incomplete. Retry or switch to Local.') from None
def project(key):
    if not re.fullmatch('[a-f0-9]{32}',key):abort(404)
    d=root/key
    if not (d/'project.json').exists():abort(404)
    q=json.loads((d/'project.json').read_text(encoding='utf8'))
    if q.get('engine')!='story3d':abort(400)
    return d,q
options=dict(place=['shop','home','park','street','door'],shot=['pair','close','wide','detail'],obj=['','ball','clock','coin','watch','phone','key','star','heart','letter','gift','sign','book','gem','closed'],action=['talk','think','look','walk','run','jump','laugh','knock','point','hold','give','throw','catch','door','grab','drop'],tone=['auto',*tones],voice=['bm_fable','af_nicole','am_puck','bm_george','af_bella','af_heart','bf_emma','am_michael'])
@app.get('/cutroom/<key>')
def story_cut_room(key):
    d,q=project(key)
    state=(d/'status').read_text(encoding='utf8')
    if state!='Ready':return jsonify(state=state)
    m=json.loads((d/'movie.json').read_text(encoding='utf8'))
    return jsonify(state=state,beats=m['beats'],options=options,post=notes(q),q=q)
@app.post('/cutroom/<key>')
def change_story_cut(key):
    from animation_routes import story_job
    d,q=project(key)
    if (d/'status').read_text()!='Ready':abort(409)
    beats=json.loads((d/'movie.json').read_text(encoding='utf8'))['beats']
    data=request.get_json();i=data.get('index')
    if type(i)!=int or not 0<=i<len(beats):abort(400)
    b=beats[i];k=str(i)
    line=str(data.get('text','')).strip()
    if not line or len(line)>200 or '\n' in line:return jsonify(error='Use one spoken line of up to 200 characters.'),400
    for name in options:
        if name in data and data[name] not in options[name]:abort(400)
        if name in ('action','obj','place','shot') and name in data:b[name]=data[name]
    if 'actor' in data:
        j=data['actor']
        if type(j)!=int or not 0<=j<len(q['names']):abort(400)
        b.update(actor=j,other=0 if j else 1)
    b['text']=line
    if data.get('redo'):b['variant']=int(b.get('variant',0))+1
    q['lines'][i]=line
    q['cast'][k]=data.get('voice',q['cast'][k])
    q.setdefault('tones',{}).setdefault(k,'auto')
    if 'tone' in data:q['tones'][k]=data['tone']
    q['script']='\n'.join(('' if n=='narrator' else n.title()+': ')+v for n,v in zip(q['speakers'],q['lines']))
    q.update(inputMode='script',parentCut=key,sceneIndex=i,lockedBeats=beats,title=q['title'].split(' · Cut ')[0]+' · Cut '+str(q.get('cut',1)+1),cut=q.get('cut',1)+1)
    target=root/uuid.uuid4().hex;target.mkdir()
    (target/'project.json').write_text(json.dumps(q),encoding='utf8')
    status(target,'Queued');pool.submit(story_job,target,q)
    return jsonify(id=target.name)




@app.post('/cutroom/engagement/import')
def import_hour_stats():
    import csv,io,math
    from release_notes import posting
    raw=request.get_json().get('csv','')
    if not isinstance(raw,str) or not 0<len(raw)<1000000:abort(400)
    cleaned=['hour_utc,engagement_rate']
    try:
        for row in csv.DictReader(io.StringIO(raw.lstrip('\ufeff'))):
            h=int(row['hour_utc']);rate=float(row['engagement_rate'].strip().rstrip('%'))
            if not (0<=h<=23 and math.isfinite(rate) and 0<=rate<=100):raise ValueError()
            cleaned.append(f'{h},{rate}')
        if len(cleaned)<2:raise ValueError()
    except (KeyError,ValueError,AttributeError,TypeError,csv.Error):
        return jsonify(error='Expected hour_utc (0–23) and engagement_rate (0–100), one row per post.'),400
    dest=root.parent/'audience-hours.csv'
    temp=dest.with_suffix('.'+uuid.uuid4().hex+'.tmp')
    temp.write_text('\n'.join(cleaned),encoding='utf8');temp.replace(dest)
    return jsonify(posting=posting())

