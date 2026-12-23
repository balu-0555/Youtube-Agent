import unittest
from unittest.mock import patch
import floor_studio,film_art,story_pass

class OddStudio(unittest.TestCase):
    def test_repeat(self):
        self.assertTrue(story_pass.flags(['I discovered a bloodstained key.','I found the bloodstained key in the basement.']))
    def test_missing_twin(self):
        self.assertTrue(story_pass.check_brief(['I walked home.'],{'topic':'My twin came home.'}))
    def test_cache(self):
        q=dict(lines=['The lock turned.','I ran.'],palette='film',format='Short',story={'1':'local-'+'a'*64},artNotes={'0':'skeleton key'})
        with patch.object(film_art,'ready',return_value=True),patch.object(film_art,'render_image',return_value='paint-'+'b'*64) as render,patch.object(film_art.Path,'exists',return_value=True):
            for i in range(2):film_art.prepare_art(q,report=lambda *_:None)
            self.assertEqual(render.call_count,1)
            self.assertNotIn('skeleton',render.call_args.args[0])
            q['palette']='pastel'
            film_art.prepare_art(q,report=lambda *_:None)
            self.assertEqual(render.call_count,2)
            self.assertTrue(q['story']['1'].startswith('local-'))
    def test_screens(self):
        c=floor_studio.app.test_client()
        for url in ['/','/editor']:
            with c.get(url) as response:
                self.assertIn(b'Ink &amp; ember',response.data)
