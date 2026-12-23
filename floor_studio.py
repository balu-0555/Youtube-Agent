from studio import app,root,pool,status,serve,request,send_from_directory,jsonify,abort,uuid,sys,subprocess
from pathlib import Path
import shutil
base=Path('Floor13')
allowed={f.stem for f in (base/'voices').glob('*.wav') if not f.stem.endswith('-medium')}
@app.get('/casting')
def casting():return send_from_directory('Floor13','Casting.html')
def recut(d,a,m):
    try:
        status(d,'Recording and rendering Floor 13')
        subprocess.run([sys.executable,'thriller.py','recast',str(d),a,m],capture_output=True,timeout=1200,check=True)
        status(d,'Ready')
    except Exception as exc:
        status(d,'Failed - '+str(exc))
        (d/'error.log').write_bytes(getattr(exc,'stderr',None) or str(exc).encode())
@app.post('/cast-render')
def cast():
    data=request.json
    if not isinstance(data,dict) or any(not isinstance(data.get(k),str) or data[k] not in allowed for k in ['alex','maya']):abort(400)
    d=root/uuid.uuid4().hex
    d.mkdir()
    shutil.copyfile(base/'Part1/project.json',d/'project.json')
    status(d,'Queued')
    pool.submit(recut,d,data['alex'],data['maya'])
    return jsonify(id=d.name)
app.config["RECUT"]=recut
import room_routes,producer_routes,animation_routes
def recover():
    for marker in root.glob('*/status'):
        try:
            if marker.read_text(encoding='utf8').startswith(('Queued','Writing','Discovering','Choosing','Checking','Loading','Performing','Aligning','3D shot','Rendering shot','Illustrating','Recording')):
                status(marker.parent,'Interrupted - Studio closed before this job finished.')
        except OSError:continue
@app.post('/retry/<key>')
def retry(key):
    import json,re
    if not re.fullmatch('[a-f0-9]{32}',key):abort(404)
    old=root/key
    if not (old/'status').exists() or not (old/'status').read_text(encoding='utf8').startswith(('Failed','Interrupted')):abort(400)
    q=json.loads((old/'project.json').read_text(encoding='utf8'))
    if q.get('theme') not in producer_routes.styles or not q.get('genre'):raise ValueError('Open this older project in the advanced editor.')
    if not q.get('script'):return producer_routes.automatic_from(q)
    d=root/uuid.uuid4().hex
    d.mkdir()
    shutil.copyfile(old/'project.json',d/'project.json')
    status(d,'Queued')
    pool.submit(producer_routes.work,d,'render')
    return jsonify(id=d.name)
if __name__=='__main__':
    recover()
    serve(app,host='127.0.0.1',port=8770,threads=6,max_request_body_size=512*1024**2)
