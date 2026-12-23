"""Offline contract tests for Studio's auto-producer and human review boundary."""
import unittest,io,json,tempfile
from pathlib import Path
from unittest.mock import patch
import floor_studio
import producer_routes as p
from production import prepare

class Tests(unittest.TestCase):
    def setUp(self):
        # The installed voice catalog is private local state.
        for catalog in ('production.voices','producer_routes.voices'):
            self.enterContext(patch(catalog,return_value={'bm_fable','af_nicole'}))
        self.t=tempfile.TemporaryDirectory(dir='.')
        self.addCleanup(self.t.cleanup)
        self.d=Path(self.t.name)
        # Preflight checks only the existence of these effects.
        self.enterContext(patch('production.bank',self.d))
        for cue in ('bell','rain'):
            (self.d/(cue+'.wav')).touch()
        self.c=p.app.test_client()
        self.q=dict(voice='bm_fable',roles='Mira=af_nicole',format='Short',speed='1.0',music='Off',theme='night-file',genre='fiction',part='2',structure='Serial',memory='Mira locked the bell in her desk.',topic='',nicheBrief='Noir',effects='Auto')
    def test_sequel_does_not_scan(self):
        responses=[dict(title='The desk',lines=['The desk bell rang.','Mira: Who has the key?'],hooks=['a','b','c'],description='A question.',continuity='The bell rang.'),dict(review='Review scene two.')]
        with patch.object(p,'local_call',side_effect=responses) as call,patch.object(p.pool,'submit') as submit:
            p.automatic_job(self.d,self.q,True)
            self.assertEqual([x.args[0] for x in call.call_args_list],[p.write_story,p.preflight])
            project=json.loads((self.d/'project.json').read_text())
            self.assertEqual(project['lines'][1],'Who has the key?')
            self.assertEqual(project['cast']['1'],'af_nicole')
            self.assertEqual(project['decisions'][0]['effect'],'bell')
            submit.assert_called_once_with(p.work,self.d,'render')
    def test_missing_memory_does_not_render(self):
        with patch.object(p.pool,'submit') as submit:
            p.automatic_job(self.d,dict(self.q,memory=''),True)
            self.assertTrue((self.d/'status').read_text().startswith('Failed'))
            submit.assert_not_called()
    def test_new_cut_cannot_reuse_approval(self):
        with patch.object(p,'root',self.d):
            key='a'*32
            job=self.d/key
            job.mkdir()
            (job/'status').write_text('Ready')
            video=job/'video.mp4'
            video.write_bytes(b'original')
            response=self.c.post('/producer/review',json=dict(id=key,reviewed=True),headers={'X-Studio':'1'})
            self.assertEqual(response.status_code,200)
            video.write_bytes(b'changed')
            self.assertNotEqual((job/'review.sha256').read_text(),p.digest(job))
    def test_quality_gate(self):
        bad=dict(title='Test',lines=['night-file. A stage direction.','Then she ran, but'],hooks=[],description='',continuity='')
        with patch.object(p,'local_call',return_value=bad),patch.object(p.pool,'submit') as submit:
            p.automatic_job(self.d,self.q,True)
            self.assertTrue((self.d/'status').read_text().startswith('Script review required'))
            submit.assert_not_called()
            self.assertTrue((self.d/'project.json').exists())
    def test_options(self):
        for name in p.styles:
            q=prepare(dict(self.q,theme=name,lines=['[Hushed, 0.13, rain] Mira: Listen.','The bell rang.']))
            self.assertEqual(q['pauses']['0'],.13)
            self.assertEqual(q['lines'][0],'Listen.')
            self.assertEqual(q['decisions'][0]['effect'],'rain')
            self.assertTrue(q['tight'])
        with self.assertRaises(ValueError):prepare(dict(self.q,lines=['Unknown: Hello.']))
        with self.assertRaises(ValueError):prepare(dict(self.q,lines=['[5] Hello.']))
    def test_no_automatic_delivery(self):
        r=self.c.post('/producer/start/publish',json={},headers={'X-Studio':'1'})
        self.assertEqual(r.status_code,404)
        self.assertEqual(self.c.post('/producer/automatic',json={}).status_code,403)
        with patch.object(p,'root',self.d):
            resp=self.c.post('/producer/automatic',json=dict(self.q,genre='facts',discover=True,model='test'),headers={'X-Studio':'1'})
            self.assertEqual(resp.status_code,400)

if __name__=='__main__':unittest.main()


