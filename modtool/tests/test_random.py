"""Tests of the randomizer. python tests/test_random.py GAME_FOLDER [FIRST_SEED HOW_MANY]   (GAME_FOLDER is only read)"""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from newpal_mod import changes, files, names, randomize, story  # noqa: E402
from newpal_mod.random_tables import POOL, SOLD  # noqa: E402

GAME = sys.argv.pop(1)
FIRST, MANY = (int(sys.argv.pop(1)), int(sys.argv.pop(1))) if len(sys.argv) > 2 else (0, 4)
DB = files.Database({n: open(os.path.join(GAME, n), 'rb').read() for n in files.ALL})
low = lambda f: f.tag & 0xFFFF


def values(db):
    return {k: [(f.tag, f.value) for f in r.fields] for k, r in db.records.items()}


class Seeds(unittest.TestCase):
    def test_seeds(self):
        for n in range(FIRST, FIRST + MANY):
            for strength in randomize.STRENGTHS:
                with self.subTest(seed=n, strength=strength):
                    self.look(*randomize.apply(DB, randomize.settings('s%d' % n, strength))[:2])

    def look(self, new, told):
        self.assertEqual(list(new.records), list(DB.records))
        story_items = {r.number for r in DB.records.values() if names.group(r) == 'item'} - set(POOL)
        for key, old in DB.records.items():
            now = new.records[key]
            if old.kind == 'event':
                self.assertEqual([f.tag for f in old.fields], [f.tag for f in now.fields])
                for a, b in zip(old.fields, now.fields):
                    if a.tag == story.MARK + story.GIFT:
                        if a.value[0] in story_items or a.value[1] < 0 or a.value[0] in randomize.ASKED and old.number < randomize.CHESTS:
                            self.assertEqual(a.value, b.value, key)         # story things are given and taken as before
                        else:
                            self.assertIn(b.value[0], POOL)
                    elif isinstance(a.value, str) and a.value != b.value:
                        self.assertNotIn('\0', b.value)
                        self.assertLessEqual(len(b.value.encode('cp950')), story.LONGEST)
            for f in now.fields:
                if low(f) == 0xF001 and old.file == 7:
                    self.assertLessEqual(len(f.value), max(39, len(next(g.value for g in old.fields if low(g) == 0xF001))), key)
        for hero in range(2000, 2005):                                      # no spell for the same hero again
            spells = [f.value[1] for k, r in new.records.items() if r.kind == 'person' and (r.number == hero or (r.number - 200000) // 100 == hero - 2000)
                      for f in r.fields if low(f) == 0x1001 and f.value[0] == 220]
            self.assertEqual(len(spells), len(set(spells)))
        for hero, name in enumerate(range(2000, 2005)):                     # one 金蠶王 (3 levels) = one spell, on the map and in fights
            number = lambda r, n: [f.value[1] for f in r.fields if low(f) == 0x1001 and f.value[0] == n]
            start = number(DB.records['person:%d' % name], 5)[0]
            learn = [n for n in range(1, 100) if 'person:%d' % (200000 + hero * 100 + n) in new.records and number(new.records['person:%d' % (200000 + hero * 100 + n)], 220)]
            for level in range(start, min(start + 60, 97), 3):
                self.assertEqual(sum(level < n <= level + 3 for n in learn), 1)
        self.assertEqual([f.value[1] & 1 for f in new.records['thing:3901'].fields if low(f) == 1 and f.value[0] == 8], [0])
        pack = [f.value for f in new.records['script:4218'].fields if low(f) == 0x2041 and f.value[0] < 9999]
        self.assertEqual(sorted(pack), [(3005, 1), (3901, 1), (3903, 1), (3904, 1), (3906, 1), (3959, 1)])
        said = ''.join(f.value for f in new.records['event:195'].fields if isinstance(f.value, str))
        for text in randomize.LUGGAGE_TEXTS.values():
            self.assertIn(text, said)
        for thing, used in ((3901, 65535), (3903, 65535), (3904, 65535)):   # never used up
            self.assertEqual([f.value[1] for f in new.records['thing:%d' % thing].fields if low(f) == 1 and f.value[0] == 6], [used])
        king = {f.value[0]: f.value[1] for f in DB.records['thing:3959'].fields if low(f) == 1}
        for n in (1, 2):
            self.assertEqual([f.value[2] for f in new.records['script:%d' % king[n]].fields if low(f) == 0x200B and f.value[1] == 5], [3])
        for (shop, place), thing in SOLD.items():
            goods = [f.value[0] for f in new.records['script:%d' % shop].fields if low(f) == 0x2042]
            self.assertEqual(goods[place], thing)
            self.assertEqual(len(goods), len(set(goods)))
        for r in new.records.values():                                      # the fights hold only monsters that exist
            if r.kind == 'script' and r.file in (1, 2, 3):
                for f in r.fields:
                    if low(f) == 0x2005 and len(f.value) == 2 and f.value[0] > 3:
                        self.assertIn('person:%d' % (f.value[0] // 10 * 10 + 4), new.records)


class Layer(unittest.TestCase):
    def setUp(self):
        self.c = changes.Changes(DB)
        if randomize.is_random(DB):
            with self.assertRaises(changes.BadChange):
                self.c.set_random(randomize.settings('a'))
            self.skipTest('this folder holds a random game already')

    def test_same_and_other(self):
        self.c.set_random(randomize.settings('a')); one = values(self.c.base)
        self.c.set_random(randomize.settings('b')); self.assertNotEqual(one, values(self.c.base))
        self.c.set_random(randomize.settings('a')); self.assertEqual(one, values(self.c.base))
        self.c.undo('random', None, 'random')
        self.assertEqual((self.c.count(), values(self.c.base)), (0, values(DB)))
        self.assertEqual(self.c.build(), DB.data)

    def test_boxes(self):
        """A text too long for its box is shown again and again and the thing never comes: every box must fit."""
        for seed in ('newpal-1', 't33841', 't391256'):
            self.c.set_random(randomize.settings(seed))
            new, old, seen = files.Database(self.c.build()).story, DB.story, 0
            for name, file in list(new.files.items()) + list(old.files.items()):        # the head holds the size
                self.assertEqual(struct.unpack_from('<2H', file.data, 2), story.stored_size(len(file.data)), name)
            for event, commands in new.events.items():
                for (tag, text, name, at), (_, before, _, _) in zip(commands, old.events[event]):
                    number = tag - story.MARK
                    if isinstance(text, str) and text != before and number in (4, 6, 90):
                        size = struct.unpack_from('<2H', new.files[name].data, at + (6 if number == 90 else 10))
                        self.assertTrue(story.fits(text, *size), (seed, event, text, size))
                        seen += 1
            self.assertGreater(seen, 500)

    def test_groups_are_apart(self):
        """Switching a group off leaves the others as they were."""
        full = randomize.apply(DB, randomize.settings('a'))[1]
        part = randomize.apply(DB, randomize.settings('a', groups=['shops', 'power']))[1]
        self.assertEqual([t for t in full if t[0] in ('shops', 'power')], part)

    def test_edits_on_top(self):
        place = next(n for n, f in enumerate(DB.records['person:1594'].fields) if f.value[0] == 16)
        self.c.set('person:1594', place, 1, 77)
        self.assertEqual(self.c.set_random(randomize.settings('a')), [])
        copy = self.c.copy('thing:4301')
        self.assertEqual(self.c.record('person:1594').fields[place].value[1], 77)
        text, made = self.c.to_json(), self.c.build()
        again = changes.Changes(DB)
        self.assertEqual(again.load_json(text), [])
        self.assertEqual(again.build(), made)
        self.assertIn(copy, again.base.records)
        self.assertEqual([r['type'] for r in again.listing()][:2], ['random', 'copy'])

    def test_bad_settings(self):
        for bad in ({'seed': ''}, {'seed': 'a', 'strength': 'x'}, {'seed': 'a', 'strength': 'mild', 'groups': []}, {'seed': 'a', 'strength': 'mild', 'groups': ['no']}, {'seed': 'a', 'strength': 'mild', 'groups': None, 'rules': 99}):
            with self.assertRaises(changes.BadChange):
                self.c.set_random(bad)
        self.assertEqual(self.c.count(), 0)


if __name__ == '__main__':
    unittest.main()
