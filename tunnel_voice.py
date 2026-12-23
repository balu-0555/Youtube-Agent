import performance as p
from pathlib import Path
import json
d=Path('OddHourStories/Tunnel')
d.mkdir(exist_ok=True)
lines=["Felix dug his way out of prison with a teaspoon.","Every night, he followed a map he'd stolen from the warden.","Six months later, he pushed up the last floorboard.","Freedom!","Good morning, Felix.","The map was upside down."]
q=dict(lines=lines,voice='bm_fable',speed=1.09,cast={'3':'am_puck','4':'bm_george'},pauses={'0':.1,'1':.10,'2':.18,'3':.29,'4':.22,'5':.02},tempo={'3':.94,'4':.94,'5':.96})
if __name__=='__main__':
 p.record(d,q)
 print((d/'lines.json').read_text())
