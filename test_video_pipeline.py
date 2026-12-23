import floor_studio as s,unittest,subprocess,io,tempfile
import video_shots as v
from pathlib import Path
from unittest.mock import patch
class Video(unittest.TestCase):
 def test_motion(self):
    c=s.app.test_client()
    h={'X-Studio':'1'}
    with tempfile.TemporaryDirectory() as td, patch.object(v,'bank',Path(td)):
        f=Path(td)/'test.mp4'
        subprocess.run([v.ff.get_ffmpeg_exe(),'-v','error','-f','lavfi','-i','testsrc2=size=180x320:rate=24:duration=1',str(f)],check=True)
        r=c.post('/producer/video',data={'file':(io.BytesIO(f.read_bytes()),'test.mp4')},headers=h)
        self.assertEqual(r.status_code,200)
        seq=list(v.frames(r.json['mode'],(180,320),24))
        self.assertEqual(len(set(i.tobytes() for i in seq)),24)
        q=dict(title='Test',theme='night-file',palette='motion',script='One.',story={})
        self.assertEqual(c.post('/make',json=q,headers=h).status_code,400)
 def test_plan(self):
    c=s.app.test_client()
    q=dict(topic='A twin',genre='fiction',palette='motion',format='Short',theme='night-file',structure='Standalone')
    with patch.object(s.producer_routes,'generate',return_value=dict(lines=['I saw my twin.','She ran.','I followed.'],frames=['a','b','c'],title='test',hooks=['a','b','c'],continuity='x',description='x')):
        r=c.post('/producer/write',json=q,headers={'X-Studio':'1'})
        self.assertEqual(r.json['artNotes']['2'],'c')
