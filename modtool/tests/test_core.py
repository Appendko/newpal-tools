"""python tests/test_core.py GAMEFOLDER   The game folder is only read; everything is written to a temporary folder."""
import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from newpal_mod import changes, files, formulas, install, links, names, places, story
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
        lost = [o for r in DB.records.values() for _, o, _ in links.outgoing(r) if o not in DB.records]; maps = {'scene:0', 'scene:22'} | {'event:%d' % n for n in range(3001, 3006)}      # left over in the original
        self.assertLessEqual({o for o in lost if o.startswith(('scene:', 'event:'))}, maps); lost = [o for o in lost if o not in maps]; self.assertLess(len(lost), 10, lost[:12])
    def test_every_field_has_words(self):
        for r in DB.records.values():
            for n in range(len(r.fields)): names.describe(r, n)


class Lists(unittest.TestCase):
    def setUp(self): self.c = changes.Changes(DB)
    def test_every_list_comes_back_the_same(self):
        kinds = list(self.c.list_kinds.values()); self.assertEqual(kinds.count('shop'), 26); self.assertGreater(kinds.count('fight'), 380)
        for key in self.c.list_kinds: self.c.set_list(key, self.c.entries(key))
        self.assertEqual(self.c.count(), 0); self.assertEqual(self.c.build(), RAW)
    def test_shop(self):
        key = 'script:58003'; old = self.c.entries(key); self.c.set_list(key, old[1:] + [3001, 3466]); d = files.Database(self.c.build())
        self.assertEqual([f.value[0] for f in d.records[key].fields if f.tag & 0xFFFF == 0x2042], old[1:] + [3001, 3466])
        self.assertEqual({k for k in DB.records if [(f.tag, f.value) for f in DB.records[k].fields] != [(f.tag, f.value) for f in d.records[k].fields]}, {key})
    def test_fight(self):
        key = 'script:2808'; self.assertEqual(self.c.entries(key), [[264, 7]]); self.c.set_list(key, [[194, 6], [194, 7], [1234, 8]]); d = files.Database(self.c.build())
        mine = [f.value for f in d.records[key].fields if f.tag & 0xFFFF in (0x2005, 0x2048, 0x203A, 0x203E) and f.value[0 if f.tag & 0xFFFF == 0x2005 else 1] in (196, 197, 1238, 267)]
        self.assertEqual([v for v in mine if len(v) == 2], [(196, 6), (197, 7), (1238, 8)]); self.assertIn((3, 1238, 3, 10), mine); self.assertFalse(any(267 in v for v in mine))
    def test_refused(self):
        for key, bad in (('script:58003', []), ('script:58003', [6401]), ('script:58003', ['3001']), ('script:58003', list(range(3001, 3001 + 20))), ('script:2808', [[194, 7], [194, 7]]),
                         ('script:2808', [[194, 3]]), ('script:2808', [[2000, 7]]), ('script:2808', [194]), ('script:519', [1])):
            with self.assertRaises(changes.BadChange): self.c.set_list(key, bad)
    def test_mod_file(self):
        self.c.set_list('script:2808', [[194, 6]]); self.c.set_list('script:58003', [3001]); self.c.set(*POWER, -20); text = self.c.to_json(); d = changes.Changes(DB); self.assertEqual(d.load_json(text), [])
        self.assertEqual((d.edits, d.lists), (self.c.edits, self.c.lists)); self.assertEqual(d.build(), self.c.build()); self.assertEqual(len(d.listing()), 3)
        wrong = json.loads(text); wrong['changes'][1]['old'] = [[1, 2]]; self.assertEqual(len(changes.Changes(DB).load_json(json.dumps(wrong))), 1)
        d.undo('script:2808', None, 'list'); self.assertNotIn('script:2808', d.lists)
    def test_other_edits_in_the_same_record(self):
        key = 'script:2808'; n = place(key, 0x2014, 7); music = len(DB.records[key].fields) - 1; self.c.set(key, n, 1, 300); self.c.set_list(key, [[194, 6], [194, 7], [194, 8]])
        r = files.Database(self.c.build()).records[key]; self.assertEqual(r.fields[n].value[1], 300); self.assertEqual(r.fields[-1].value, DB.records[key].fields[music].value)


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
            f.install(c.build(), ''); self.assertEqual(sorted(n for n in os.listdir(d) if n.endswith(('.dat', '.act'))), before)
            f.restore(); self.assertEqual(sorted(os.listdir(d)), before)
    def test_install_change_restore(self):
        self.assertEqual(self.f.install(self.c.build(), self.c.to_json()), ['GFight1.dat']); self.assertEqual(self.now(), self.c.build()); self.assertEqual(self.f.originals(), RAW)
        self.c.set(*POWER, -30); self.f.install(self.c.build(), self.c.to_json()); self.assertEqual(self.now(), self.c.build()); self.assertEqual(self.f.originals(), RAW)
        self.f.restore(); self.assertEqual(self.now(), RAW); self.assertFalse(os.path.exists(self.f.backup)); self.assertEqual(sorted(os.listdir(self.dir)), sorted(files.ALL))
    def test_backup_of_an_older_version(self):
        """it has no maps.dat"""
        c = changes.Changes(DB); c.set(*POWER, 20); self.f.install(c.build(), 'mod'); os.remove(os.path.join(self.f.backup, 'maps.dat'))
        path = os.path.join(self.f.backup, install.STATE); state = json.loads(read(path)); [state[k].pop('maps.dat') for k in ('files', 'originals')]; put(path, json.dumps(state).encode())
        new = install.Folder(self.f.path); self.assertEqual(new.originals(), RAW); self.assertEqual(new.foreign(), [])
        new.restore(); self.assertEqual({n: read(os.path.join(self.f.path, n)) for n in files.ALL}, RAW)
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


class Story(unittest.TestCase):
    """Texts and gifts of the story files."""
    def test_tables_end_at_the_first_event(self):
        """talk1 and talk4 have 701 numbers; event 100 (a new game) comes right after them and must stay whole when texts grow."""
        db = files.Database({n: open(os.path.join(GAME, n), 'rb').read() for n in files.ALL})
        self.assertEqual([story.table_length(db.story.files[n].data) for n in story.NAMES], [701, 1001, 1001, 701] + [1001] * 4)
        changed = {e: [v + '好' if isinstance(v, str) and '\ufffd' not in v and t - story.MARK != 194 else v for t, v, _, _ in c] for e, c in db.story.events.items()}
        again = story.Story({**{n: f.data for n, f in db.story.files.items()}, **db.story.build(changed)})
        for event, commands in again.events.items():
            self.assertEqual([c[1] for c in commands], changed[event], event)

    def setUp(self):
        from newpal_mod import story
        self.story, self.c = story, changes.Changes(DB)

    def spot(self, command):
        for key, record in self.c.base.records.items():
            if record.kind == 'event':
                for place, field in enumerate(record.fields[1:], 1):
                    if field.tag == self.story.MARK + command:
                        yield key, place, field.value

    def test_longer_and_shorter_texts_keep_every_jump(self):
        places = [s for s in self.spot(4) if '\ufffd' not in s[2]][::9]
        for n, (key, place, old) in enumerate(places):
            self.c.set(key, place, None, old + '%N多一行字' if n % 2 and len(old.encode('cp950')) < 180 else '%C6短')
        built = self.c.build()
        for name in self.story.NAMES:
            a, b = self.story.File(RAW[name]), self.story.File(built[name])
            place_a = {at: n for n, (at, _, _) in enumerate(a.commands)}
            place_b = {at: n for n, (at, _, _) in enumerate(b.commands)}
            self.assertEqual({n: place_a.get(at) for n, at in a.starts.items()}, {n: place_b.get(at) for n, at in b.starts.items()})
            def leads(file, where):
                return [where.get(int.from_bytes(file.data[p:p + 4], 'little') + 0x200) for at, number, size in file.commands for p in self.story._jumps(number, at, size)]
            self.assertEqual(leads(a, place_a), leads(b, place_b))

    def test_text_follows_gift(self):
        key, place, (thing, count) = next(s for s in self.spot(128) if self.c._follow(s[0], s[1], 0, 3451))
        new = 3451 if thing != 3451 else 3452
        self.c.set(key, place, 0, new)
        self.assertEqual(self.c.count(), 2)
        self.assertTrue(any(isinstance(f.value, str) and f.value.endswith(self.c.name('thing:%d' % new)) for f in self.c.record(key).fields[place - 4:place]))
        again = changes.Changes(DB)
        self.assertEqual(again.load_json(self.c.to_json()), [])
        self.assertEqual(again.edits, self.c.edits)
        self.c.undo(key, place, 0)
        self.assertEqual(self.c.count(), 0)

    def test_bad_values(self):
        key, place, _ = next(self.spot(4))
        for bad in ('', '%Q', 'a%', '行\n', '字' * 101, '😀'):
            with self.assertRaises(changes.BadChange):
                self.c.set(key, place, None, bad)
        key, place, _ = next(self.spot(128))
        for value, bad in ((0, 999999), (0, 61439), (1, 0), (1, 100)):
            with self.assertRaises(changes.BadChange):
                self.c.set(key, place, value, bad)

    def money(self, command):
        for key, record in self.c.base.records.items():
            if record.kind == 'event':
                for place, field in enumerate(record.fields[1:], 1):
                    if field.tag == self.story.MONEY + command:
                        yield key, place, field.value

    def test_price_takes_its_check_along(self):
        key, place, (_, old) = next(s for s in self.money(self.story.PAY) if self.c._follow(s[0], s[1], 1, 7))
        self.c.set(key, place, 1, 30000)
        self.assertEqual(sorted(self.c.edits.values()), [29999, 30000])
        again = changes.Changes(files.Database(self.c.build()))
        self.assertEqual(again.base.records[key].fields[place].value, (0, 30000))
        self.c.undo(key, place, 1)
        self.assertEqual(self.c.count(), 0)

    def test_fights_shops_and_money_change_only_their_bytes(self):
        fight = next(s for s in self.spot(777) if 2000 <= s[2][0] < 3000 and s[2][0] != 2220)
        shop = next(s for s in self.spot(777) if s[2][0] >= 58000 and s[2][0] != 58003)
        get = next(self.money(self.story.GET))
        short = next(self.money(self.story.SHORT))
        for (key, place, _), value, new in ((fight, 0, 2220), (shop, 0, 58003), (get, 1, 32767), (short, 1, 12)):
            self.c.set(key, place, value, new)
        built = self.c.build()
        for name in self.story.NAMES:
            self.assertEqual(len(built[name]), len(RAW[name]))
        different = sum(a != b for n in self.story.NAMES for a, b in zip(built[n], RAW[n]))
        self.assertTrue(4 <= different <= 8, different)
        for (key, place, _), value, bad in ((fight, 0, 58003), (fight, 0, 5234), (shop, 0, 2220), (shop, 0, 1), (get, 1, 32768), (get, 1, -1)):
            with self.assertRaises(changes.BadChange):
                self.c.set(key, place, value, bad)

    def test_list_shows_only_events_with_something_to_edit(self):
        from newpal_mod import server
        app = server.App()
        app.changes = self.c
        found = app.list('event')
        self.assertEqual(found['all'], sum(any(self.story.editable(f.tag) for f in r.fields) for r in DB.records.values() if r.kind == 'event'))
        self.assertTrue(1800 < found['all'] < 5000, found['all'])
        self.assertEqual(app.list('event', '納命來')['all'], 1)

    def test_every_command_has_a_name(self):
        from newpal_mod import names
        for record in DB.records.values():
            if record.kind == 'event':
                for place in range(1, len(record.fields)):
                    self.assertNotIn('不明指令', names.describe(record, place)[0][1])

    def test_original_texts_fit_the_limit(self):
        for command in self.story.EDIT:
            for _, _, text in self.spot(command):
                self.assertLessEqual(len(text.encode('cp950', 'replace')), self.story.LONGEST)


class Maps(unittest.TestCase):
    """People and settings of maps.dat. Person 2315 = 紫蓉, map 122."""
    def setUp(self): self.c = changes.Changes(DB)
    def set(self, person, word, new): self.c.set('role:%d' % person, word + 1, 0, new)
    def test_only_the_changed_numbers_move(self):
        self.set(2315, places.X, 95); self.c.set('scene:122', places.EFFECTS + 1, 0, 0x110); out = self.c.build()
        self.assertEqual([n for n in RAW if out[n] != RAW[n]], ['maps.dat']); self.assertEqual(len(out['maps.dat']), len(RAW['maps.dat']))
        new = places.Places(out['maps.dat']); self.assertEqual(new.people[2315][1][places.X], 95); self.assertEqual(new.scenes[122][1][places.EFFECTS], 0x110)
        self.assertEqual([k for k in new.people if new.people[k] != DB.places.people[k]], [2315]); self.assertEqual([k for k in new.scenes if new.scenes[k] != DB.places.scenes[k]], [122])
    def test_bad_values(self):
        for word, new in ((places.EVENT, 9999), (places.LOOK, 12345), (places.X, 157), (places.X, -1), (places.Y, 140), (places.PATH, 65000), (places.FACE, 50), (places.MAP, 1), (places.NUMBER, 1)):
            with self.assertRaises(changes.BadChange, msg=(word, new)): self.set(2315, word, new)
        self.assertEqual(self.c.edits, {}); self.set(2315, places.EVENT, 0)
    def test_look_takes_movement_and_direction_along(self):
        """a look without a picture for them stops the game: Act Err(Misc:newRoleInit)"""
        for person in list(DB.places.people)[::40]:
            for look in sorted(DB.places.looks)[::30]:
                self.set(person, places.LOOK, look); words = [f.value[0] for f in self.c.record('role:%d' % person).fields[1:]]; self.assertIn(tuple(words[places.LOOK:places.FACE + 1]), DB.places.poses)
        text = self.c.to_json(); other = changes.Changes(DB); self.assertEqual(other.load_json(text), []); self.assertEqual(other.edits, self.c.edits); self.assertEqual(files.Database(self.c.build()).places.people.keys(), DB.places.people.keys())
        for person in list(DB.places.people)[::40]: self.c.undo('role:%d' % person, places.LOOK + 1, 0)
        self.assertEqual(self.c.edits, {})
    def test_broken_file(self):
        for bad in (b'', RAW['maps.dat'][:700], RAW['maps.dat'][:50000], b'\xff' * 3000):
            with self.assertRaises(files.BadFile): files.Database({**RAW, 'maps.dat': bad})


class Steps(unittest.TestCase):
    """Adding, removing and moving the steps of an event. Event 2308 = 紫蓉: start, ground, speech, ground off, wait, shop, end."""
    SAY = ['say', '%C6測試：%N%C5你好']
    def setUp(self): self.c = changes.Changes(DB); self.s = self.c.steps
    def events(self): return [k for k, r in DB.records.items() if r.kind == 'event']
    def where(self, key):
        """for every jump and every event of a file: the command it leads to, told by its bytes without jumps and its number among equal ones"""
        import struct
        from newpal_mod import story
        out = {}
        for name, f in key.story.files.items():
            place = {at: n for n, (at, _, _) in enumerate(f.commands)}
            out[name] = [[f.commands[place[struct.unpack_from('<I', f.data, p)[0] + story.START]][1:] if struct.unpack_from('<I', f.data, p)[0] + story.START in place else None for p in story._jumps(number, at, size)] for at, number, size in f.commands if len(story._jumps(number, at, size))]
        return out
    def test_original_order_is_allowed_everywhere(self):
        for key in self.events():
            plan = self.s.original(key); self.assertIsNone(self.s.problem(key, plan), key); self.assertIsNone(self.s.too_long(key, plan), key)
            self.assertEqual([p for p, _ in self.s.order(key, plan)], list(range(1, len(DB.records[key].fields))), key)
    def test_new_steps_in_every_place(self):
        added = 0
        for key in self.events()[::3]:
            new, n = [], 0
            for state, entry, block, _ in self.s.layout(key, self.s.original(key)):
                new.append(entry)
                if state and n < 30: new.append([self.SAY, ['give', 3101, 2], ['notice', '你好'], ['money', 5], ['wait', 100]][n % 5]); n += 1
            if n: self.c.set_plan(key, new); added += n
        out = self.c.build(); self.assertGreater(added, 5000); self.assertEqual([n for n in RAW if out[n] != RAW[n] and not n.startswith('talk')], [])
        new = files.Database(out); self.assertEqual(self.where(new), self.where(DB)); self.assertEqual({k: r.fields[-1].tag for k, r in new.records.items() if r.kind == 'event'}, {k: r.fields[-1].tag for k, r in DB.records.items() if r.kind == 'event'})
        other = changes.Changes(DB); self.assertEqual(other.load_json(self.c.to_json()), []); self.assertEqual(other.plans, self.c.plans); self.c.clear(); self.assertEqual(self.c.build(), RAW)
    def test_everything_loose_taken_out(self):
        for key in self.events():
            blocks = self.s.read(key)[0]
            if any(b.kind for b in blocks): self.c.set_plan(key, [b.first for b in blocks if b.kind is None])
        self.assertEqual(self.where(files.Database(self.c.build())), self.where(DB))
    def test_the_skeleton_is_safe(self):
        key = 'event:2308'; p = self.s.original(key); self.assertEqual([b.kind for b in self.s.read(key)[0]], [None, None, 'say', None, None, 'shop', None])
        for bad in (p[1:], p[:-1], [p[1], p[0]] + p[2:], p + [self.SAY], [self.SAY] + p, p + [p[2]], p + [999], [p[0], p[2], p[1]] + p[3:], 'x', p[:1] + [['say']] + p[1:], p[:1] + [['say', '選%B 是 .']] + p[1:], p[:1] + [['give', 99999, 1]] + p[1:],
                    p[:1] + [['give', 3101, 0]] + p[1:], p[:1] + [['money', 40000]] + p[1:], p[:1] + [['fight', 58015]] + p[1:], p[:1] + [['sound', 31999]] + p[1:], p[:1] + [['wait', True]] + p[1:], p[:1] + [[]] + p[1:], p[:1] + [['notice', '字' * 17]] + p[1:]):
            with self.assertRaises(changes.BadChange, msg=bad): self.c.set_plan(key, bad)
        self.assertEqual(self.c.plans, {}); ask = 'event:592'; self.assertFalse(any(b.kind for b in self.s.read(ask)[0][:6]))
    def test_edit_and_plan_together(self):
        key = 'event:2308'; p = self.s.original(key); place = next(n for n, f in enumerate(DB.records[key].fields) if f.tag & 0xFFF == 4 and isinstance(f.value, str))
        self.c.set(key, place, None, '%C6紫蓉：%N%C5改過的字'); self.c.set_plan(key, p[:1] + [self.SAY] + p[1:]); texts = [f.value for f in files.Database(self.c.build()).records[key].fields if isinstance(f.value, str)]
        self.assertEqual(texts, [self.SAY[1], '%C6紫蓉：%N%C5改過的字']); self.c.set_plan(key, p[:2] + p[3:]); self.assertEqual([f.value for f in files.Database(self.c.build()).records[key].fields if isinstance(f.value, str)], [])
        self.c.undo(key, None, 'plan'); self.assertEqual(self.c.count(), 1)
    def test_too_long(self):
        """the game reads 32 KB at once"""
        with self.assertRaises(changes.BadChange): self.c.set_plan('event:2308', self.s.original('event:2308')[:1] + [self.SAY] * 61 + self.s.original('event:2308')[1:])
        big = ['say', '%N'.join(['字' * 16] * 6)]
        from newpal_mod import steps
        before, steps.RUN = steps.RUN, 500
        try:
            p = self.s.original('event:2308')
            with self.assertRaises(changes.BadChange): self.c.set_plan('event:2308', p[:1] + [big] * 5 + p[1:])
        finally: steps.RUN = before


class Copies(unittest.TestCase):
    """New items and spells."""
    def setUp(self): self.c = changes.Changes(DB)
    def name(self, key, text):
        place = next(n for n, f in enumerate(self.c.base.records[key].fields) if f.tag & 0xFFFF == 0xF000); self.c.set(key, place, None, text); return place
    def test_every_thing(self):
        """one copy of everything that may be copied: nothing old changes, and the new one reads back the same"""
        from newpal_mod import copies
        wanted, used = {}, set()
        for r in DB.records.values():
            if r.kind != 'thing': continue
            try: free = [n for n in copies.choices(DB, r.number) if n not in used]
            except copies.NoCopy: self.assertTrue(any(a <= r.number <= b for a, b, _ in copies.WORN) or copies.is_weapon(r.number) and not copies._who(r).value[1] & 0x80, r.number); continue
            if free: used.add(free[0]); wanted[free[0]] = (r.number, r.number)
        self.assertGreater(len(wanted), 150); new = files.Database(copies.add(RAW, wanted)); self.assertEqual(set(new.records) - set(DB.records), {'thing:%d' % n for n in wanted})
        for k, r in DB.records.items(): self.assertEqual([(f.tag, f.value) for f in r.fields], [(f.tag, f.value) for f in new.records[k].fields], k)
        for n, (old, _) in wanted.items():
            a, b = DB.records['thing:%d' % old], new.records['thing:%d' % n]; same = lambda r: [(f.tag, f.value) for f in r.fields[1:] if not (copies.is_weapon(n) and copies.is_who(f))]; self.assertEqual(same(a), same(b)); self.assertEqual(b.number, n)
            if a.file != copies.SPELL_FILE and any(f.tag & 0xFFFF == 1 and f.value[0] == 1 and f.value[1] not in copies.EMPTY for f in a.fields): self.assertEqual(copies.acts_on_map(n), copies.acts_on_map(old), (old, n))
            if copies.is_weapon(n): self.assertEqual(copies._who(b).value[1] & 0xF8, 0x80)
            if a.file != copies.SPELL_FILE: self.assertTrue(copies.has_picture(new.data, n)); self.assertFalse(copies.has_picture(RAW, n))
    def test_number_ranges(self):
        from newpal_mod import copies
        for key in ('thing:3051', 'thing:3101', 'thing:3151', 'thing:3201', 'thing:3251', 'thing:3301', 'thing:3351', 'person:2000', 'nothing'):
            with self.assertRaises(changes.BadChange, msg=key): self.c.copy(key)
        for old, low, high in ((3459, 3301, 3467), (3402, 3301, 3467), (4301, 4308, 4350), (4401, 4410, 4450), (3003, 3001, 3904), (3952, 3960, 4000), (6401, 6401, 6450), (6901, 6901, 6950)):
            key = self.c.copy('thing:%d' % old); new = self.c.base.records[key].number; self.assertTrue(low <= new <= high, (old, new)); self.assertFalse(any(a <= new <= b for a, b, _ in copies.WORN))
    def test_edit_use_and_remove(self):
        a = self.c.copy('thing:4301'); self.name(a, '新果子'); s = self.c.copy('thing:6401'); self.name(s, '新劍術'); number, spell = (self.c.base.records[k].number for k in (a, s)); self.c.set_picture(a, 3901)
        self.c.set_list('script:58015', self.c.entries('script:58015') + [number]); key = 'event:2308'; p = self.c.steps.original(key); self.c.set_plan(key, p[:1] + [['give', number, 2], ['learn', 2000, spell]] + p[1:])
        out = self.c.build(); new = files.Database(out); self.assertEqual((new.names[a], new.names[s]), ('新果子', '新劍術')); self.assertEqual({n for n in RAW if out[n] != RAW[n]}, {'gitem.dat', 'gmagic.dat', 'GeIndex.dat', 'talk3.dat', files.PICTURES} | {n for n in ('GFight1.dat', 'GFight2.dat', 'GFight3.dat', 'GFight4.dat') if out[n] != RAW[n]})
        other = changes.Changes(DB); self.assertEqual(other.load_json(self.c.to_json()), []); self.assertEqual(other.copies, self.c.copies); self.assertEqual(other.build(), out); self.assertEqual(other.load_json(self.c.to_json()), [])
        for k in (a, s):
            with self.assertRaises(changes.BadChange): self.c.undo(k, None, 'copy')
        self.assertEqual(self.c.build(), out); self.c.undo(key, None, 'plan'); self.c.undo('script:58015', None, 'list'); self.c.undo(a, None, 'copy'); self.c.undo(s, None, 'copy'); self.assertEqual(self.c.count(), 0); self.assertEqual(self.c.build(), RAW)
    def test_copy_of_a_changed_thing_and_of_a_copy(self):
        self.name('thing:4301', '改過的'); a = self.c.copy('thing:4301'); b = self.c.copy(a); self.assertNotEqual(a, b); new = files.Database(self.c.build()); self.assertEqual((new.names[a], new.names[b]), ('改過的', '改過的')); self.c.clear(); self.assertEqual(self.c.build(), RAW)
    def test_new_weapon_is_only_for_the_leader(self):
        from newpal_mod import copies
        place = next(n for n, f in enumerate(DB.records['thing:3459'].fields) if copies.is_who(f)); value = 1; self.c.set('thing:3459', place, value, 0xF3)
        key = self.c.copy('thing:3459'); self.assertEqual(copies._who(files.Database(self.c.build()).records[key]).value[1], 0x83)
        for who in (0xA3, 0xC3, 0x93, 0x8B):
            with self.assertRaises(changes.BadChange): self.c.set(key, place, value, who)
        self.c.set(key, place, value, 0x82); self.assertEqual(copies._who(files.Database(self.c.build()).records[key]).value[1], 0x82)
    def test_bad_mod_files(self):
        import json
        good = self.c.copy('thing:4301'); text = self.c.to_json(); self.c.clear()
        for change in ({'copy': 99999}, {'copy': 3101}, {'copy': 'x'}, {'picture': 3999}, {'picture': None}, {'record': 'thing:3101'}, {'record': 'thing:3105'}, {'record': 'thing:4399'}, {'record': 'thing:99999'}, {'record': 'thing:-5'}, {'record': 7}, {'record': 'thing'}):
            d = json.loads(text); d['changes'][0].update(change); self.assertEqual(len(self.c.load_json(json.dumps(d))), 1, change); self.assertEqual(self.c.copies, {}, change)
        self.assertEqual(self.c.load_json(text), []); self.assertEqual(list(self.c.copies), [int(good[6:])]); self.assertEqual(self.c.build()[files.PICTURES] == RAW[files.PICTURES], False)
    def test_learn(self):
        key = 'event:2308'; p = self.c.steps.original(key)
        for bad in (['learn', 2009, 6401], ['learn', 2000, 3101], ['learn', 2000, 1], ['learn', 2000], ['learn', '2000', 6401]):
            with self.assertRaises(changes.BadChange, msg=bad): self.c.set_plan(key, p[:1] + [bad] + p[1:])


if __name__ == '__main__': unittest.main()
