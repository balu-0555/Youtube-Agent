from series_room import load,check,home,read
from studio import app,pool,status,root,request,jsonify,abort,send_from_directory,uuid
import json,threading,shutil
lock=threading.Lock()
@app.get('/room')
def room():return send_from_directory('.','room.html')
@app.get('/room/data')
def data():return jsonify(config=load(),bank=read(home/'foley/index.json'))
@app.get('/room/effect/<name>')
def effect(name):
    if name not in read(home/'foley/index.json'):abort(404)
    return send_from_directory(home/'foley',name+'.wav')
@app.post('/room/<action>')
def work(action):
    recut=app.config["RECUT"]
    if action not in ('check','save','render'):abort(404)
    cfg=request.json
    try:issues=check(cfg)
    except (TypeError,ValueError) as ex:return jsonify(error=str(ex)),400
    if issues or action=='check':return jsonify(issues=issues)
    with lock:
        temp=home/'room.tmp'
        temp.write_text(json.dumps(cfg,indent=2))
        temp.replace(home/'room.json')
    if action=='save':return jsonify(message='Direction and series notes saved.')
    d=root/uuid.uuid4().hex
    d.mkdir()
    (d/'direction.json').write_text(json.dumps(cfg))
    shutil.copyfile(home/'Earshot/project.json',d/'project.json')
    status(d,'Queued')
    pool.submit(recut,d,'bm_fable','af_nicole')
    return jsonify(message='Rendering in Exports.',id=d.name)

