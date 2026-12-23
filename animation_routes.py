from studio import app,root,pool,send_from_directory,status,jsonify,uuid,subprocess,sys
import json,zipfile
@app.get('/animation/tunnel')
def pilot_watch():
    return send_from_directory('OddHourStories/Tunnel','video.mp4',conditional=True)
def run_animation(d):
    try:
        status(d,'Rendering shot sequence locally')
        subprocess.run([sys.executable,'toon_render.py',str(d)],check=True,timeout=1500,stderr=subprocess.PIPE)
        with zipfile.ZipFile(d/'package.zip','w') as z:
            for f in ['video.mp4','captions.srt','voice.wav','project.json','thumbnail.jpg']:z.write(d/f,f)
        status(d,'Ready')
    except Exception as e:status(d,'Failed - '+str(e))
@app.post('/animation/tunnel')
def pilot_job():
    d=root/uuid.uuid4().hex
    d.mkdir()
    (d/'project.json').write_text(json.dumps(dict(title='The Teaspoon Escape',engine='toon')))
    status(d,'Queued')
    pool.submit(run_animation,d)
    return jsonify(id=d.name)

from studio import request
def story_job(d,q):
    try:
        if q['inputMode']=='idea':
            from studio import models
            from producer_routes import generate
            if q.get('writer')=='gemini':
                from room_api import gemini as generate
                model='gemini-3.1-flash-lite'
            else:
                available=models()
                if not available:raise ValueError('Start Ollama or paste a script.')
                model=next((v for v in ['qwen3:8b','qwen2.5:7b','qwen2.5:3b'] if v in available),available[0])
            base_generate=generate
            def generate(job,prompt,fields):
                return base_generate(job,'Chosen genre and tone: '+q.get('genre','Auto')+'. Respect this genre throughout. '+prompt,fields)
            from story_editor import compose
            q['model']=model
            flags=compose(q,generate,lambda message:status(d,message))
            (d/'project.json').write_text(json.dumps(q),encoding='utf8')
            if flags:
                status(d,'Script review required - '+flags[0]);return
        status(d,'Loading animation voices')
        with (d/'render.log').open('wb') as log:
            r=subprocess.run([sys.executable,'story_movie.py','render',str(d)],stderr=log,stdout=log,timeout=7200)
        if r.returncode:
             
            if b'Line too long' in (d/'render.log').read_bytes():raise ValueError('Line too long. Shorten it or edit the full script.')
            raise RuntimeError('Local animation failed. See render.log in the project folder.')
        status(d,'Ready')
    except Exception as e:status(d,'Failed - '+str(e)[:200])
@app.post('/animation/story')
def new_story():
    data=request.get_json()
    text=str(data.get('topic','')).strip()
    if not 1<=len(text)<=12000: return jsonify(error='Enter up to 12,000 characters.'),400
    mode=data.get('inputMode','script')
    if mode not in ('idea','script'):return jsonify(error='Choose script or idea.'),400
    if mode=='script' and len(text.split())<5:return jsonify(error='Paste a script or use Idea mode.'),400
    voice=data.get('voice','bm_fable')
    if voice not in ['bm_fable','af_nicole','af_heart','am_michael']:return jsonify(error='Choose a narrator.'),400
    q=dict(writer='gemini' if data.get('writer')=='gemini' else 'local',genre=str(data.get('genre','Auto')).strip()[:60],title=str(data.get('title','')).strip()[:85] or text.splitlines()[0][:68],topic=text,engine='story3d',palette='story3d',inputMode=mode,script=text if mode=='script' else '',format='Wide' if data.get('format')=='Wide' else 'Short',voice=voice)
    d=root/uuid.uuid4().hex
    d.mkdir()
    (d/'project.json').write_text(json.dumps(q),encoding='utf8')
    status(d,'Queued');pool.submit(story_job,d,q)
    return jsonify(id=d.name)


import room_api
