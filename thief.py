from pathlib import Path
import json
from thriller import p,render
d=Path('Floor13/VoiceThief')
d.mkdir(exist_ok=True)
lines=[
"My missing sister called to warn me about the woman in our lift.",
"Three years I'd been putting up these posters.",
"That night, I was taking the last one down",
"when my phone rang.",
"Alex, don't let her hear you. She can copy your voice.",
"I covered my mouth.",
"The lift stopped on our floor.",
"As kids, we'd talk through the wall.",
"Three knocks meant, are you there? Two meant yes.",
"I knocked on the doors.",
"Two came back.",
"The doors opened.",
"Even the scar on her lip was there.",
"Did you give up looking for me?",
"Never, Maya. I swear.",
"She turned to our front door, and in my voice, she said,",
"Mum? It's me. Open up."]
def record():
    q=dict(title="Floor 13 | The Voice Thief - Part 1",voice='bm_fable',cast={'4':'af_nicole','13':'af_nicole'},lines=lines,script='\n'.join(lines),speed=1,format='Short',theme='night-file',tight=True,description="Alex has one rule to follow. Can he stay silent when his missing sister asks him a question? Original supernatural fiction.",delivery={},pauses={})
    for i,(line,gap) in enumerate(zip(lines,[.14,.09,.02,.13,.16,.09,.1,.06,.1,1.48,.32,.08,.18,.24,.21,.22,.8])):
        parts={4:["Alex, don't let her hear you.","She can copy your voice."],8:["Three knocks meant, are you there?","Two meant yes."],14:["Never, Maya.","I swear."],16:["Mum?","It's me.","Open up."]}.get(i,[line])
        curve={4:[.6,1.2,-.45],5:[0,-.7],13:[.25,-.3,1],14:[1.15,.8,-.3],15:[0,-.7],16:[.2,.65,-.4]}.get(i,[0,.3,-.35])
        q['delivery'][str(i)]=[(line,1.06 if i not in (13,14,16) else 1,curve,1,.12 if j<len(parts)-1 else 0) for j,line in enumerate(parts)]
        q['pauses'][str(i)]=gap
    (d/'project.json').write_text(json.dumps(q,indent=2))
    p.record(d,q)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='voice':record()
    else:render(d)
