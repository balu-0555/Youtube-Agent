import os,subprocess,sys,time,urllib.request,webbrowser
from pathlib import Path
os.chdir(Path(__file__).parent)
def online(url):
    try:
        with urllib.request.urlopen(url,timeout=2) as r:return r.status==200
    except OSError:return False
if not online('http://127.0.0.1:11434/api/tags'):
    try:subprocess.Popen(['ollama','serve'],creationflags=subprocess.CREATE_NO_WINDOW,env=dict(os.environ,OLLAMA_HOST='127.0.0.1:11434'))
    except OSError:print('Ollama unavailable. Manual scripts still work.')
url='http://127.0.0.1:8770/'
proc=None
if not online(url):
    with open('studio-server.log','ab') as log:
        proc=subprocess.Popen([sys.executable,'floor_studio.py'],stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    for _ in range(160):
        if proc.poll() is not None:break
        if online(url):break
        time.sleep(.25)
if online(url):webbrowser.open(url)
else:raise SystemExit('Studio failed to start. See studio-server.log for details.')
