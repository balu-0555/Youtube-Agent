"""Per-shot local illustration, deterministic caching and offline fallback planning."""
import hashlib,json,re,subprocess,uuid,math
from pathlib import Path
from odd import tags
root=Path('local-art')
weights=root/'art.safetensors'
exe=root/'engine/sd-cli.exe'
bank=Path('shot-library')
bank.mkdir(exist_ok=True)
palettes={
'film':'cinematic painted movie still, realistic moody lighting, deep petrol shadows and warm practical lights, realistic perspective, intricate gouache brush strokes, atmospheric, film grain',
'etching':'gothic illustrated novel, copperplate engraving, rich velvety black ink, ivory crosshatching, one vermilion highlight, high contrast, meticulous woodcut',
'pastel':'hand-painted animated short film background, delicate luminous watercolor, beautiful golden hour, lavender shadows, atmospheric haze, painterly, nostalgic'}
angles=['establishing wide angle','close up detail','low angle shot','over the shoulder view','macro shot','eye level composition','wide silhouette','top down shot']
def ready():return exe.is_file() and weights.is_file() and weights.stat().st_size==2133804992
def terms(line):return set(re.findall(r'[a-z]{3,}',line.lower()))
def rank(line):
    keys=terms(line)
    return sorted(((len(keys & terms(t)),n) for n,t in enumerate(tags)),reverse=True)
def art(q,i):
    line=q['lines'][i]
    notes=q.get('artNotes',{}).get(str(i),'')
    prompt=re.sub(r'\bskeleton key\b','antique brass door key with ornate bow',notes or line,flags=re.I)
    lens=angles[i%len(angles)]
    style=palettes.get(q.get('palette'),palettes['film'])
    return f'{lens}, {prompt[:250]}, {style}, fully clothed, no text'
def render_image(prompt,vertical,seed):
    from PIL import Image
    ident=hashlib.sha256(json.dumps([prompt,vertical,seed,'lcm-4-v1']).encode()).hexdigest()
    result=bank/(ident+'.jpg')
    if not result.exists():
        tmp=bank/(uuid.uuid4().hex+'.png')
        w,h=(384,640) if vertical else (640,384)
        cmd=[str(exe),'-m',str(weights),'-p',prompt,'-W',str(w),'-H',str(h),'--steps','4','--cfg-scale','1','--sampling-method','lcm','-s',str(seed),'-t','6','-o',str(tmp)]
        run=subprocess.run(cmd,capture_output=True,timeout=460,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if run.returncode or not tmp.exists():raise RuntimeError('Local illustration failed: '+(run.stderr+run.stdout)[-240:].decode(errors='replace'))
        with Image.open(tmp) as im:
            im=im.convert('RGB')
            if max(b-a for a,b in im.getextrema())<22:raise RuntimeError('Empty image from model')
            output=tmp.with_suffix('.jpg')
            im.save(output,quality=96)
            output.replace(result)
        tmp.unlink(missing_ok=True)
    return 'paint-'+ident
def prepare_art(q,d=None,report=print,only=None):
    if q.get('palette') not in palettes or q.get('episode'):return
    modes=q.setdefault('story',{})
    signatures=q.setdefault('shotKeys',{})
    log=[]
    used=set(modes.values())
    for i,line in enumerate(q['lines']):
        if only is not None and i!=only:continue
        k=str(i);old=modes.get(k,'auto')
        sig=hashlib.sha256(json.dumps([line,q.get('palette'),q.get('format'),q.get('artNotes',{}).get(k,'')]).encode()).hexdigest()
        if old!='auto' and not old.startswith('paint-') and not (k in signatures and old.startswith('plate-')):continue
        if signatures.get(k)==sig and (old.startswith('plate-') or (old.startswith('paint-') and (bank/(old[6:]+'.jpg')).exists())):continue
        report(f'Illustrating {i+1} / {len(q["lines"])}')
        prompt=art(q,i);seed=int(sig[:7],16)+i
        chosen=None
        if ready():
            try:chosen=render_image(prompt,q.get('format')=='Short',seed)
            except (RuntimeError,subprocess.TimeoutExpired) as e:
                if d:(d/'art-error.log').write_text(str(e))
        if not chosen and ready():raise ValueError(f"Illustration {i+1} failed. Retry to resume, or upload a shot in the editor.")
        if not chosen:
            choices=[(s,n) for s,n in rank(q.get('artNotes',{}).get(k) or line) if f'plate-{n}' not in used and s]
            if not choices:raise ValueError(f'Scene {i+1} needs artwork. Upload an image or change the visual description.')
            chosen='plate-'+str(choices[0][1])
        modes[k]=chosen;used.add(chosen);signatures[k]=sig
        log.append(dict(index=i,mode=chosen,prompt=prompt,seed=seed))
        if d:
            tmp=d/'plan.tmp';tmp.write_text(json.dumps(q),encoding='utf8');tmp.replace(d/'project.json')
            (d/'shots-log.json').write_text(json.dumps(log,indent=2))

