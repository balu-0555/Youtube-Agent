import unittest,tempfile,json,io
from unittest.mock import patch
from pathlib import Path
import floor_studio as server,studio,producer_routes as pr
class TestSimple(unittest.TestCase):
    def setUp(self):
        # The installed voice catalog is private local state.
        for catalog in ('production.voices','producer_routes.voices'):
            self.enterContext(patch(catalog,return_value={'bm_fable','af_nicole'}))
        self.tmp=tempfile.TemporaryDirectory(dir='.')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        for m in (server,studio,pr):
            p=patch.object(m,'root',self.root);p.start();self.addCleanup(p.stop)
        self.c=studio.app.test_client()
        self.key='a'*32
        self.d=self.root/self.key
        self.d.mkdir()
        self.q=dict(title='Test',genre='fiction',theme='night-file',format='Short',speed='1.0',voice='bm_fable',topic='A lost letter',model='qwen2.5:3b',structure='Standalone',script='Hello.')
        self.project()
    def project(self):
        (self.d/'project.json').write_text(json.dumps(self.q))
    def post(self,url):
        return self.c.post(url,json={},headers={'X-Studio':'1'})
    def test_bad_export(self):
        studio.status(self.d,'Ready')
        (self.d/'project.json').write_text('{')
        self.assertIn('Unreadable',self.c.get('/state').json[0]['status'])
    def test_retry_new_id(self):
        studio.status(self.d,'Performing 3 / 6')
        server.recover()
        with patch.object(server.pool,'submit') as submit:
            r=self.post('/retry/'+self.key)
            self.assertNotEqual(self.key,r.json['id'])
            submit.assert_called_once()
        self.assertTrue((self.d/'status').read_text().startswith('Interrupted'))
    def test_stale_model(self):
        self.q.pop('script');self.project()
        studio.status(self.d,'Failed - no model')
        with patch.object(pr,'models',return_value=['backup']),patch.object(pr.writer,'submit') as writer:
            r=self.post('/retry/'+self.key)
            self.assertEqual(r.status_code,200)
            self.assertEqual(writer.call_args.args[2]['model'],'backup')
    def test_ready_protected(self):
        studio.status(self.d,'Ready')
        server.recover()
        self.assertEqual(self.post('/retry/'+self.key).status_code,400)
    def test_second_attempt(self):
        with patch.object(pr,'model_call',side_effect=[ValueError('Invalid response'),{'lines':['ok']}]):
            self.assertEqual(pr.generate({},'test',{})['lines'],['ok'])
    def test_routes(self):
        for path in ['/','/editor','/editor?edit='+self.key]:
            r=self.c.get(path);self.assertEqual(r.status_code,200);r.close()
if __name__=='__main__':unittest.main()

