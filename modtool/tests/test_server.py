"""python tests/test_server.py GAMEFOLDER   The whole way through the local page's requests, on a temporary copy."""
import http.client, json, os, shutil, sys, tempfile, threading, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from newpal_mod import files, server
GAME = sys.argv.pop(1) if len(sys.argv) > 1 else os.environ.get('NEWPAL_DATA', '')


class Server(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); [shutil.copy(os.path.join(GAME, n), self.dir) for n in files.ALL]
        self.s, self.address = server.serve(key='k'); threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def tearDown(self): self.s.shutdown(); self.s.server_close(); shutil.rmtree(self.dir)
    def raw(self, method, path, body=None, **head):
        c = http.client.HTTPConnection('127.0.0.1', self.s.server_port); c.request(method, path, body, head); r = c.getresponse(); d = r.read(); c.close(); return r.status, d
    def ask(self, name, **a): return json.loads(self.raw('POST', '/api/' + name, json.dumps(a), **{'X-Key': 'k'})[1])
    def test_strangers(self):
        self.assertEqual(self.raw('GET', '/')[0], 404); self.assertEqual(self.raw('POST', '/api/start', '{}')[0], 403); self.assertEqual(self.raw('POST', '/api/start', '{}', **{'X-Key': 'k', 'Host': 'evil.example'})[0], 403)
        self.assertEqual(self.raw('GET', '/?key=k')[0], 200); self.assertEqual(self.raw('GET', '/?key=k', Host='evil.example')[0], 404)
        for bad in ('_need', '__init__', 'nothing', 'changes', 'folder'): self.assertFalse(self.ask(bad)['ok'], bad)
    def test_way(self):
        self.assertFalse(self.ask('list', group='spell')['ok']); self.assertFalse(self.ask('open', folder=os.path.join(self.dir, 'no'))['ok'])
        r = self.ask('open', folder=self.dir); self.assertTrue(r['ok'], r); self.assertFalse(r['installed'])
        self.assertEqual([x['key'] for x in self.ask('list', group='spell', text='御劍術')['rows']], ['thing:6401'])
        s = self.ask('record', key='script:519'); f = next(x for x in s['fields'] if x['label'] == '威力'); self.assertEqual(f['now'], 10); self.assertIn('御劍術', [u['name'] for u in s['users']])
        self.assertTrue(self.ask('set', key='script:519', place=f['place'], value=1, new=20)['ok'])
        p = self.ask('predict', key='thing:6401', strength=89, spirit=56, mp=0, defence=0, target='person:194'); self.assertEqual([(x['old'], x['new']) for x in p['rows']], [(98, 170)])
        self.assertFalse(self.ask('set', key='script:519', place=f['place'], value=1, new='a')['ok']); self.assertEqual(self.ask('edits')['rows'][0]['new'], 20)
        m = self.ask('mod')['text']; self.assertEqual(self.ask('install')['written'], ['GFight1.dat']); self.assertEqual(self.ask('open', folder=self.dir)['count'], 1)
        self.ask('clear'); self.assertEqual(self.ask('load', text=m)['problems'], []); r = self.ask('restore'); self.assertFalse(r['installed']); self.assertEqual(r['count'], 1)
        for n in files.ALL:
            with open(os.path.join(self.dir, n), 'rb') as a, open(os.path.join(GAME, n), 'rb') as b: self.assertEqual(a.read(), b.read())
    def test_warnings(self):
        self.ask('open', folder=self.dir)
        def one(key, label): return next(f for f in self.ask('record', key=key)['fields'] if f['label'] == label)
        f = one('person:200011', '增加：最大 HP'); self.assertFalse(f['bad']); self.assertIn('10 到 15', f['note'])
        self.ask('set', key='person:200011', place=f['place'], value=1, new=100); self.assertTrue(one('person:200011', '增加：最大 HP')['bad'])
        for new, bad in (('一' * 5, False), ('一' * 6, True)):
            f = one('thing:6401', '名字'); self.ask('set', key='thing:6401', place=f['place'], value=None, new=new); self.assertEqual(one('thing:6401', '名字')['bad'], bad)
    def test_steps(self):
        self.ask('open', folder=self.dir); key = 'event:2308'; rows = lambda: self.ask('record', key=key)['steps']['rows']; old = rows(); self.assertEqual(len(old), 7)
        self.assertTrue(self.ask('addstep', key=key, index=1, step=['say', '第一句'])['ok']); self.assertEqual(rows()[2]['words'], '說話：第一句'); self.assertTrue(self.ask('movestep', key=key, index=2, up=False)['ok']); self.assertEqual(rows()[3]['words'], '說話：第一句')
        self.assertTrue(self.ask('setstep', key=key, index=3, step=['say', '第二句'])['ok']); self.assertTrue(self.ask('dropstep', key=key, index=2)['ok']); self.assertEqual([r['words'] for r in rows()][2], '說話：第二句'); self.assertEqual(self.ask('edits')['rows'][0]['type'], 'plan')
        for bad in (dict(index=0), dict(index=99), dict(index=True), dict(index=-1)): self.assertFalse(self.ask('dropstep', key=key, **bad)['ok'], bad)
        self.assertEqual(self.ask('install')['written'], ['talk3.dat']); self.assertEqual(self.ask('open', folder=self.dir)['count'], 1); self.ask('undo', key=key, place=None, value='plan'); self.assertEqual(rows(), old); self.ask('restore')
    def test_text_limits(self):
        self.ask('open', folder=self.dir)
        for key, most in (('thing:3101', 39), ('thing:6401', 42)):
            for n, bad in ((most, False), (most + 1, True)):
                one = lambda: next(f for f in self.ask('record', key=key)['fields'] if f['label'] == '說明')
                self.ask('set', key=key, place=one()['place'], value=None, new='字' * n); self.assertEqual(one()['bad'], bad, (key, n))
    def test_item_name_that_freezes_the_game(self):
        self.ask('open', folder=self.dir); f = next(f for f in self.ask('record', key='thing:3101')['fields'] if f['label'] == '名字')
        for new, ok in (('五個中文字', True), ('ABCDEFGHIJ', True), ('五個中文字a', False), ('六個中文字啊', False)): self.assertEqual(self.ask('set', key='thing:3101', place=f['place'], value=None, new=new)['ok'], ok, new)
        mod = json.loads(self.ask('mod')['text']); text = json.dumps(mod, ensure_ascii=False).replace('ABCDEFGHIJ', 'ABCDEFGHIJK'); self.ask('clear'); r = self.ask('load', text=text); self.assertEqual(len(r['problems']), 1); self.assertEqual(r['count'], 0)
    def test_new_thing(self):
        self.ask('open', folder=self.dir); r = self.ask('copy', key='thing:4301'); self.assertTrue(r['ok']); d = self.ask('record', key=r['key']); self.assertTrue(d['copy']['new']); self.assertEqual(d['copy']['picture'], 4301); self.assertTrue(self.ask('picture', key=r['key'], number=3901)['ok'])
        self.assertIn(r['key'], [x['key'] for x in self.ask('list', group='item', text='')['rows']]); self.assertIn(int(r['key'][6:]), [x['number'] for x in self.ask('choices', kind='shop')['rows']]); self.assertFalse(self.ask('copy', key='thing:3101')['ok']); self.assertIn('鞋子', self.ask('record', key='thing:3101')['copy']['why'])
        self.assertIn('all_item.act', self.ask('install')['written']); self.assertEqual(self.ask('open', folder=self.dir)['count'], 1); self.assertTrue(self.ask('record', key=r['key'])['copy']['new']); self.ask('undo', key=r['key'], place=None, value='copy'); self.assertEqual(self.ask('edits')['rows'], []); self.ask('restore')
        for n in files.ALL:
            with open(os.path.join(self.dir, n), 'rb') as a, open(os.path.join(GAME, n), 'rb') as b: self.assertEqual(a.read(), b.read())
    def test_every_record_opens(self):
        self.ask('open', folder=self.dir); app = server.Handler.app
        for k, r in app.changes.base.records.items():
            d = app.record(k)
            if d['hits'] or d['group'] == 'monster': app.predict(k, 50, 50, 50, 'person:194', 20)


if __name__ == '__main__': unittest.main()
