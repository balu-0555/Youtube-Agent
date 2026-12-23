from pathlib import Path
import wave
from piper import PiperVoice
text="My sister called me from the thirteenth floor. Our building only has twelve."
for p in Path('../JARVIS/data/voices').glob('*.onnx'):
    model=PiperVoice.load(str(p))
    with wave.open('Floor13/voices/'+p.stem+'.wav','wb') as w:model.synthesize_wav(text,w)
    print(p.name)
