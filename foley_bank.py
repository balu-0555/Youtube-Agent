import sys,json
from pathlib import Path
sys.path.insert(0,'vendor/earshot')
from earshot.make import make
bank=Path('Floor13/foley')
bank.mkdir(exist_ok=True)
catalog={}
for key,prompt in dict(buzz='phone vibration',rain='steady rain',knock='single door knock',answer='single wood knock',bell='desk bell',slide='mechanical slide',pulse='heartbeat',hit='cinematic impact',hum='low rumble').items():
    info=make(prompt,str(bank/(key+'.wav')),seed=13+len(catalog),sr=24000,bits=16,mono=True)
    print(key,info['sound'],flush=True)
    catalog[key]=dict(prompt=prompt,design=info['sound'])
(bank/'index.json').write_text(json.dumps(catalog,indent=2))
