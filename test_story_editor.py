import unittest
from story_editor import compose,score,check
class Writer(unittest.TestCase):
 def test_rank(self):
    p={'clue':'gold coin','answer':'a hidden debt'}
    self.assertGreater(score('Every night the thief left a gold coin.','thief',p),score('Once upon a time a thief lived here.','thief',p))
 def test_rewrite(self):
    calls=[]
    def fake(q,prompt,fields):
        calls.append(prompt)
        if 'hooks' in fields:return dict(answer='old debt',clue='gold coin',proof='receipt',stakes='arrest',test='open box',hooks=['Once upon a time','A thief left a coin every night.','A bell rang.'])
        return dict(title='Coin',lines=['He opened the box.','He opened the box.'] if len(calls)==2 else ['A watch lay inside.','The receipt bore his name.'])
    q=dict(topic='thief',format='Short')
    self.assertEqual(compose(q,fake,lambda m:None),[])
    self.assertEqual(len(calls),3)
    self.assertTrue(q['script'].startswith('A thief'))
    self.assertEqual(q['alternatives'],['A thief left a coin every night.'])
 def test_moral(self):
    self.assertTrue(check(['A stranger stole the bell.','The lesson was simple.'],'bell'))

