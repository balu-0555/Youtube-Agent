import unittest,os,json,io
from unittest.mock import patch
import floor_studio,room_api
from scene_cut import direct
class RoomTests(unittest.TestCase):
 def test_gemini(self):
    body=json.dumps({'candidates':[{'content':{'parts':[{'text':'{"title":"S","lines":["A","B"]}'}]}}]}).encode()
    with patch.dict(os.environ,{'GEMINI_API_KEY':'dummy'}),patch('room_api.urllib.request.urlopen',return_value=io.BytesIO(body)) as send:
        self.assertEqual(room_api.gemini({},'brief',dict(title=0,lines=2))['lines'],['A','B'])
        req=send.call_args.args[0]
        self.assertNotIn('dummy',req.full_url)
        self.assertNotIn(b'dummy',req.data)
 def test_key(self):
    with patch.dict(os.environ,{},clear=True):
        with self.assertRaises(ValueError):room_api.gemini({},'brief',dict(title=0))
 def test_routes(self):
    rules=floor_studio.app.url_map.bind('localhost')
    self.assertEqual(rules.match('/cutroom/abc',method='POST')[0],'change_story_cut')
    self.assertEqual(rules.match('/cutroom/abc')[0],'story_cut_room')
 def test_direction(self):
    q=dict(lines=['Please hurry!','Goodnight.'],speakers=['maya','dad'],tones={'1':'warm'})
    direct(q)
    self.assertEqual(q['tones'],{'0':'urgent','1':'warm'})
 def test_anonymous(self):
    self.assertEqual(floor_studio.app.test_client().post('/cutroom/bad',json={}).status_code,403)

 def test_times(self):
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as temp,patch('room_api.root',Path(temp)/'exports'),patch('release_notes.Path',return_value=Path(temp)/'audience-hours.csv'):
        r=floor_studio.app.test_client().post('/cutroom/engagement/import',headers={'X-Studio':'1'},json={'csv':'hour_utc,engagement_rate\n'+('4,1\n14,4\n'*3)})
        self.assertIn('14:00 UTC',r.json['posting'])
