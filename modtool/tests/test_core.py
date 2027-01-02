"""python tests/test_core.py GAMEFOLDER   The game folder is only read; everything is written to a temporary folder."""
import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from newpal_mod import changes, files, formulas, install, links, names
GAME = sys.argv.pop(1) if len(sys.argv) > 1 else os.environ.get('NEWPAL_DATA', '')
def read(p):
    with open(p, 'rb') as f: return f.read()
def put(p, d, mode='wb'):
    with open(p, mode) as f: f.write(d)
RAW = {n: read(os.path.join(GAME, n)) for n in files.ALL}
DB = files.Database(RAW)
def place(key, low, first=None): return next(n for n, f in enumerate(DB.records[key].fields) if f.tag & 0xFFFF == low and (first is None or f.value[0] == first))
POWER = ('script:519', place('script:519', 0x2015), 1)


class Files(unittest.TestCase):
    def test_same_bytes(self): self.assertEqual(DB.build(), RAW)
    def test_one_byte(self):
        c = changes.Changes(DB); c.set(*POWER, -20); out = c.build()
        self.assertEqual([n for n in RAW if out[n] != RAW[n]], ['GFight1.dat']); self.assertEqual(sum(a != b for a, b in zip(out['GFight1.dat'], RAW['GFight1.dat'])), 1)
    def test_longer_name_moves_the_index(self):
        c = changes.Changes(DB); c.set('thing:6401', 1, None, '御劍術改良版'); out = c.build()
        self.assertEqual(sorted(n for n in RAW if out[n] != RAW[n]), ['GeIndex.dat', 'gmagic.dat']); self.assertEqual(len(out['gmagic.dat']), len(RAW['gmagic.dat']) + 6)
        self.assertEqual(files.Database(out).names['thing:6401'], '御劍術改良版')
    def test_text_without_end(self):
        """as an old randomizer leaves it: the end mark of a description is overwritten"""
        r = DB.records['thing:3101']; before = list(DB.records)[list(DB.records).index('thing:3101') - 1]; b = RAW['gitem.dat']; n = place(before, 0xF001); raw = DB.records[before].fields[n].raw + b'%%'
        data = {**RAW, 'gitem.dat': b.replace(raw, raw[:-2] + '滿'.encode('cp950'))}; self.assertNotEqual(data['gitem.dat'], b); d = files.Database(data); self.assertEqual(d.build(), data); self.assertEqual(len(d.records), len(DB.records)); self.assertTrue(d.records[before].fields[n].value.endswith('滿'))
        c = changes.Changes(d); c.set(before, n, None, '新的說明'); self.assertEqual(files.Database(c.build()).records[before].fields[n].value, '新的說明')
    def test_broken_files(self):
        for name in ('GeIndex.dat', 'gmon.dat'):
            for bad in (b'', RAW[name][:700], b'\0' * 3000):
                with self.assertRaises(files.BadFile): files.Database({**RAW, name: bad})


class Edits(unittest.TestCase):
    def setUp(self): self.c = changes.Changes(DB)
    def test_undo_by_old_value(self): self.c.set(*POWER, -20); self.c.set(*POWER, -10); self.assertEqual(self.c.edits, {})
    def test_refused(self):
        spell = 'thing:6401'; script = place(spell, 1, 2)
        for args in ((spell, script, 1, 99999), (spell, place(spell, 1, 10), 1, 5), (*POWER, 'x'), (*POWER, True), (*POWER, 1 << 40), (spell, 0, 0, 5), (spell, -1, 1, 5), (spell, 1, None, ''), (spell, 1, None, '100%%'), (spell, 1, None, '한'), ('thing:1', 1, 1, 1), ('script:519', POWER[1], 0, 99)):
            with self.assertRaises(changes.BadChange, msg=args): self.c.set(*args)
        self.assertEqual(self.c.edits, {})
    def test_hp_pair(self):
        self.c.set('person:234', place('person:234', 0x1001, 16), 1, 500); self.assertEqual(sorted(self.c.edits.values()), [500, 500])
    def test_mod_file(self):
        self.c.set(*POWER, -20); self.c.set('thing:6401', 1, None, '御劍術改'); self.c.about['name'] = '測試'; text = self.c.to_json()
        d = changes.Changes(DB); self.assertEqual(d.load_json(text), []); self.assertEqual(d.edits, self.c.edits); self.assertEqual(d.build(), self.c.build()); self.assertEqual(d.about['name'], '測試')
        m = json.loads(text); m['changes'][0]['old'] = -11; m['changes'].append({'record': 'x'}); m['changes'].append(5); d = changes.Changes(DB); self.assertEqual(len(d.load_json(json.dumps(m))), 3); self.assertEqual(len(d.edits), 1)
        for bad in ('', '[]', '{}', '{"format":"newpal-mod","version":9,"changes":[]}'):
            with self.assertRaises(changes.BadChange): d.load_json(bad)
    def test_shown_power(self): self.c.set(*POWER, -20); r = self.c.listing()[0]; self.assertEqual((r['old'], r['new'], r['label']), (10, 20, '威力'))
    def test_links(self):
        back = links.incoming(DB.records); self.assertIn(('thing:6401', '戰鬥中使用的腳本'), back['script:519']); self.assertTrue(any(k.startswith('script') for k, _ in back[next(k for k, r in DB.records.items() if r.file == 5 and k in back)]))
        lost = [o for r in DB.records.values() for _, o, _ in links.outgoing(r) if o not in DB.records]; self.assertLess(len(lost), 10, lost[:12])
    def test_every_field_has_words(self):
        for r in DB.records.values():
            for n in range(len(r.fields)): names.describe(r, n)


class Installing(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); [put(os.path.join(self.dir, n), d) for n, d in RAW.items()]
        self.c = changes.Changes(DB); self.c.set(*POWER, -20); self.f = install.Folder(self.dir)
    def tearDown(self): shutil.rmtree(self.dir)
    def now(self): return {n: read(os.path.join(self.dir, n)) for n in files.ALL}
    def test_capitals_of_file_names_stay(self):
        with tempfile.TemporaryDirectory() as d:
            for n in RAW: put(os.path.join(d, n.lower()), RAW[n])
            before = sorted(os.listdir(d)); f = install.Folder(d); c = changes.Changes(DB); c.set(*POWER, 30)
            f.install(c.build(), ''); self.assertEqual(sorted(n for n in os.listdir(d) if n.endswith('.dat')), before)
            f.restore(); self.assertEqual(sorted(os.listdir(d)), before)
    def test_install_change_restore(self):
        self.assertEqual(self.f.install(self.c.build(), self.c.to_json()), ['GFight1.dat']); self.assertEqual(self.now(), self.c.build()); self.assertEqual(self.f.originals(), RAW)
        self.c.set(*POWER, -30); self.f.install(self.c.build(), self.c.to_json()); self.assertEqual(self.now(), self.c.build()); self.assertEqual(self.f.originals(), RAW)
        self.f.restore(); self.assertEqual(self.now(), RAW); self.assertFalse(os.path.exists(self.f.backup)); self.assertEqual(sorted(os.listdir(self.dir)), sorted(files.ALL))
    def test_foreign_change(self):
        self.f.install(self.c.build(), ''); put(os.path.join(self.dir, 'gmon.dat'), b'x', 'ab'); self.assertEqual(self.f.foreign(), ['gmon.dat'])
        for act in (lambda: self.f.install(self.c.build(), ''), self.f.restore):
            with self.assertRaises(install.InstallError): act()
        self.f.restore(force=True); self.assertEqual(self.now(), RAW)
    def test_broken_backup(self):
        self.f.install(self.c.build(), ''); put(os.path.join(self.f.backup, 'gmon.dat'), b'x', 'ab'); mine = self.now()
        with self.assertRaises(install.InstallError): self.f.restore(force=True)
        self.assertEqual(self.now(), mine)
    def test_failure_half_way(self):
        self.c.set('person:234', place('person:234', 0x1001, 29), 1, 99); real = install._write
        def bad(path, data):
            if path == os.path.join(self.dir, 'gmon.dat') and data != RAW['gmon.dat']: raise OSError('disk full')
            real(path, data)
        install._write = bad
        try:
            with self.assertRaises(install.InstallError): self.f.install(self.c.build(), '')
        finally: install._write = real
        self.assertEqual(self.now(), RAW); self.assertEqual(self.f.foreign(), [])
    def test_export(self):
        out = os.path.join(self.dir, 'out'); self.assertEqual(install.export(self.c.build(), RAW, out, self.dir), ['GFight1.dat'])
        for where in (out, self.dir):
            with self.assertRaises(install.InstallError): install.export(self.c.build(), RAW, where, self.dir)
    def test_wrong_folder(self):
        with self.assertRaises(install.InstallError): install.Folder(os.path.join(self.dir, 'nothing'))


class Formulas(unittest.TestCase):
    """Against hits seen in the game on 2027-01-01."""
    def test_seen(self):
        for kind, power, actor, target, seen in ((11, 10, {29: 89, 35: 56}, {}, (94, 102)), (11, 18, {29: 89, 35: 56}, {}, (148, 162)), (51, 0, {29: 70}, {41: 73}, (24, 24)), (5, 0, {29: 89}, {53: 2, 41: -13}, (144, 144)), (12, 1, {23: 273}, {}, (2423, 2496)), (22, 9, {35: 99}, {65: 0}, (1, 1))):
            d = formulas.damage(kind, power, actor, target); self.assertTrue(all(abs(s / d - 1) < .055 for s in seen), (kind, d, seen))
        self.assertIsNone(formulas.damage(73, 1, {}, {}))


if __name__ == '__main__': unittest.main()
