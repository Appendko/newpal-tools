"""The randomizer: a remake of the user's randomizer v7 without its limit to names of the same length. Rules: DESIGN_RANDOM.md.

apply(database, settings) -> (new files, what was changed). Same settings and same files: same result, on every Python:
only Random.random() is used, and every group of rules has its own stream.
"""
import random
import zlib

from . import names, story
from .files import Database, Field
from .random_tables import EGGS, OFFSET, POOL, RANK, SHOPS, SOLD, SPELLS

RULES = 1                       # goes up when the same seed would give another game
STRENGTHS = ('mild', 'normal', 'wild')
GROUPS = {'fights': '戰鬥裡的怪物', 'drops': '偷到和掉落的東西', 'levels': '打怪沒有經驗，用金蠶王升級（一隻升 3 級）',
          'shops': '商店和價格', 'equipment': '裝備的能力', 'medicine': '藥和食物的效果', 'brewing': '煉蠱',
          'skills': '學到的法術', 'power': '攻擊法術的威力和耗 MP', 'gifts': '劇情和寶箱給的東西'}
KING, WORM, GUIDE, EARTH = 3959, 3902, 3901, 3071      # 金蠶王, 傀儡蟲, 引路蜂, 土靈珠
STEAL, NO_STEAL = 6252, 6901                           # 飛龍探雲手 takes the place of 氣療術
START_SPELLS = {2000: 1, 2001: 4, 2002: 2, 2003: 4}
ONLY = {6951: (2001, 2004), 6405: (2000, 2009), 6406: (2000, 2009), 6252: (2000, 2009), 6355: (2002,)}
STATS = {16: '體力', 22: '真氣', 62: '風抗', 68: '雷抗', 74: '水抗', 80: '火抗', 86: '土抗', 26: '武術', 32: '靈力', 38: '防禦', 44: '身法', 50: '吉運', 56: '毒抗'}
RANGE = {26: (5, 300), 32: (5, 300), 38: (5, 300), 44: (5, 200), 50: (5, 200)}
POISONS = {33: '赤毒', 32: '瘴毒', 34: '毒絲', 35: '屍毒'}
ONE = 2130644993                                       # "the one it is used on" in scripts
COUNT = '零一兩三四五'
LUGGAGE, LUGGAGE_EVENT = 4218, 195
LUGGAGE_TEXTS = {'一些療傷藥、一雙繡花鞋、玉鐲子': '引路蜂、驅魔香、十里香、金蠶王',
                 '一把略為生銹的鐵劍': '一個煉蠱皿',
                 '咦？%N這不是爹的配劍嗎，%N我還以為不見了呢，%N原來嬸嬸一直收藏著…': '這個叫煉蠱皿的東西是做什麼用的？%N該不會是昨天那夥苗人的…',
                 '李大哥的包袱裡，怎麼會有女孩子的東西？該不會是準備給趙姑娘的吧！': '這麼重要的東西拿到竟然沒有打開，李大哥怎麼活到現在的？'}
MOST_GIFTS = 10
ASKED, CHESTS = (3065, 3304, 3451, 3466, 4203, 4352, 4353, 4355), 7000     # later events test for or take these: given as before, except by chests (events from 7000 on)


class BadSettings(Exception):
    """Settings the randomizer does not know. The text is meant for the user."""


def settings(seed, strength='normal', groups=None):
    """Checked settings, as they are kept in a mod file."""
    groups = list(GROUPS) if groups is None else groups
    if not isinstance(seed, str) or not seed.strip() or len(seed) > 40:
        raise BadSettings('種子要有 1 到 40 個字')
    if strength not in STRENGTHS:
        raise BadSettings('沒有這種強度')
    if not isinstance(groups, list) or not groups or any(g not in GROUPS for g in groups):
        raise BadSettings('至少要選一個項目')
    return {'seed': seed.strip(), 'strength': strength, 'groups': [g for g in GROUPS if g in groups], 'rules': RULES}


class Dice:
    def __init__(self, text):
        self.next = random.Random(text).random

    def between(self, low, high):
        return low + int(self.next() * (high - low + 1))

    def small(self, low, high):
        """Like between, but small numbers are more common."""
        return low + int(self.next() ** 2.5 * (high - low + 1))

    def pick(self, things):
        return things[int(self.next() * len(things))]

    def shuffled(self, things):
        things = list(things)
        for n in range(len(things) - 1, 0, -1):
            m = int(self.next() * (n + 1))
            things[n], things[m] = things[m], things[n]
        return things


def _low(field):
    return field.tag & 0xFFFF


def _wide(number):
    return ''.join(chr(ord(c) + 0xFEE0) for c in '%+d' % number)


class Randomizer:
    def __init__(self, database, wanted):
        self.old, self.wanted = database, wanted
        self.strength = wanted['strength']
        self.changed, self.told = {}, []                # told: (group, where, before, after)

    def record(self, key):
        if key not in self.changed:
            self.changed[key] = self.old.records[key].copy()
        return self.changed[key]

    def name(self, thing):
        return self.old.names.get('thing:%d' % thing, str(thing))

    def tell(self, group, where, before, after):
        self.told.append((group, where, before, after))

    def entry(self, record, number, low=0x1001):
        """The fields `low` with this number in front."""
        return [f for f in record.fields if _low(f) == low and f.value[0] == number]

    def value(self, key, number, low=1):
        found = self.entry(self.changed.get(key) or self.old.records[key], number, low)
        return found[0].value[1] if found else None

    def keys(self, kind, file=None):
        from .files import FILES
        return [k for k, r in self.old.records.items() if r.kind == kind and (file is None or r.file == FILES.index(file))]

    def run(self):
        for group in self.wanted['groups']:
            self.dice = Dice('%s|%s|%s' % (RULES, self.wanted['seed'], group))
            getattr(self, group)()
        same = [k for k, r in self.changed.items() if [(f.tag, f.value) for f in r.fields] == [(f.tag, f.value) for f in self.old.records[k].fields]]
        for key in same:
            del self.changed[key]
        return self.changed, self.told

    # --- monsters
    def fights(self):
        from .lists import Lists
        kinds = Lists(self.old)
        wide = {'mild': (0.5, 0.5), 'normal': (1.5, 1.0), 'wild': (99, 99)}[self.strength]
        for file in ('GFight2', 'GFight3', 'GFight4'):
            for key in self.keys('script', file):
                if kinds.kind(self.old.records[key]) != 'fight':
                    continue
                record, new, before, after = self.record(key), {}, [], []
                for field in record.fields:
                    if _low(field) == 0x2005 and len(field.value) == 2 and field.value[0] > 3:
                        number, place = field.value
                        old = number // 10 * 10 + 4
                        if old == 184 or old not in RANK:
                            continue
                        near = [m for m, rank in RANK.items() if -wide[0] <= rank - RANK[old] <= wide[1] and m not in (old, 184, 54, 214)]
                        if not near:
                            near = sorted((m for m in RANK if m not in (old, 184, 54, 214)), key=lambda m: abs(RANK[m] - RANK[old]))[:3]
                        now = self.dice.pick(near)
                        new[number] = now - 4 + number % 10
                        field.value = new[number], place
                        before.append(self.old.names.get('person:%d' % old, '?'))
                        after.append(self.old.names.get('person:%d' % now, '?'))
                    elif _low(field) == 0x2048 and field.value[1] in new:
                        kind, number, what, much = field.value
                        move = OFFSET.get(new[number] // 10 * 10 + 4, (0, 0))
                        field.value = kind, new[number], what, {2: move[0], 3: move[1]}.get(what, much)
                if after:
                    self.tell('fights', '第 %d 場戰鬥' % record.number, '、'.join(before), '、'.join(after))

    def drops(self):
        pool = [t for t in POOL if t != KING]
        slots = {'偷竊': (206, 205, 204), '偷竊 2': (209, 208, 207), '掉落': (212, 211, 210)}
        for key in self.keys('person', 'gmon'):
            record = self.record(key)
            have = {f.value[0]: f for f in record.fields if _low(f) == 0x1001}
            money = [have.get(n) for n in (203, 202, 201)]
            free = [s for s in ('偷竊', '偷竊 2') if slots[s][0] not in have]
            old = {s: '%s × %d' % (self.name(have[n[0]].value[1]), have[n[1]].value[1]) for s, n in slots.items() if n[0] in have and n[1] in have}
            if all(money) and free:
                old[free[0]] = '%d 文' % money[0].value[1]
                for field, number in zip(money, slots[free[0]]):
                    have[number] = field
            for slot, (thing, count, rest) in slots.items():
                if thing in have and count in have:
                    what, much = self.dice.pick(pool), self.dice.between(1, 3)
                    have[thing].value, have[count].value = (thing, what), (count, much)
                    if rest in have:
                        have[rest].value = rest, have[rest].value[1]
                    self.tell('drops', '%s，%s' % (self.old.names.get(key, '?'), slot), old.get(slot, '沒有'), '%s × %d' % (self.name(what), much))

    def levels(self):
        for key in self.keys('person', 'gmon'):
            for field in self.entry(self.record(key), 190):
                field.value = 190, 0
        for number in (1, 2):                       # on the map, in a fight
            for field in self.record('script:%d' % self.value('thing:%d' % KING, number)).fields:
                if _low(field) == 0x200B and field.value[1] == 5:
                    field.value = field.value[0], 5, 3
        for key, step in self._level_records():
            if step >= 60:
                for field in self.entry(self.record(key), 5):
                    field.value = 5, 0
        for key in self.keys('script', 'gmagic'):
            if any(_low(f) == 0x200B and f.value[:2] in ((2001, 5), (2002, 5)) for f in self.old.records[key].fields):
                for field in self.record(key).fields:
                    if _low(field) == 0x200B and field.value[0] in (2001, 2002):
                        field.value = field.value[:2] + (0,)
        self.tell('levels', '怪物的經驗', '有', '0')
        self.tell('levels', '金蠶王', '升 1 級', '升 3 級')

    def _level_records(self):
        """[(key, how many level-ups after the first one)]"""
        out, first = [], {}
        for key in self.keys('person', 'glevel'):
            number = self.old.records[key].number
            if number >= 200000:
                hero = (number - 200000) // 100
                out.append((key, number - first.setdefault(hero, number)))
        return out

    # --- things
    def shops(self):
        pool = [t for t in POOL if t not in EGGS and t not in (KING, WORM)]
        part = {'mild': 0.5}.get(self.strength, 1)
        price = {}
        for number, (shop, low, high) in SHOPS.items():
            goods = [f for f in self.record('script:%d' % number).fields if _low(f) == 0x2042]
            old, used = [f.value[0] for f in goods], set()
            for place, field in enumerate(goods):
                thing = SOLD.get((number, place))
                if thing is None:
                    thing = field.value[0] if self.dice.next() >= part and field.value[0] in pool and field.value[0] not in used else self.dice.pick([t for t in pool if t not in used])
                used.add(thing)
                field.value = (thing,)
                price.setdefault(thing, self.dice.between(low, high))
            self.tell('shops', shop, '、'.join(map(self.name, old)), '、'.join(self.name(f.value[0]) for f in goods))
        price.update({KING: 65535, WORM: 2025})
        for thing in POOL:
            key = 'thing:%d' % thing
            old = self.value(key, 9)
            new = price[thing] if thing in price else self.dice.between(200, 1000)
            if self.strength == 'mild' and thing not in (KING, WORM) and old:
                new = max(1, int(old * (0.5 + self.dice.next() * 1.5)))
            for field in self.record(key).fields:
                if _low(field) == 1 and field.value[0] == 9:
                    field.value = 9, min(new, 65535)
                elif _low(field) == 1 and field.value[0] == 8:
                    field.value = 8, field.value[1] | 1
            self.tell('shops', '%s的價格' % self.name(thing), str(old), str(new))

    def _describe(self, thing, words):
        for field in self.record('thing:%d' % thing).fields:
            if _low(field) == 0xF001:
                field.value = '、'.join(words) if sum(map(len, words)) + len(words) - 1 <= 39 else ''.join(words)

    def equipment(self):
        done = {}
        for key in self.keys('thing', 'gitem'):
            kind, script = self.value(key, 8), self.value(key, 3)
            if kind is None or kind < 4 or 'script:%s' % script not in self.old.records:
                continue
            if script not in done:
                record = self.record('script:%d' % script)
                lines = [f for f in record.fields if _low(f) == 0x200B]
                if not lines:
                    done[script] = None
                    continue
                count = len(lines)
                if self.strength != 'mild':
                    count = self.dice.between(1, 5) if self.strength == 'wild' else min(5, max(1, count + self.dice.between(-1, 2)))
                ranges = dict(RANGE)
                stats = self.dice.shuffled(ranges)[:min(count, 5)]
                new = []
                for stat in stats:
                    low, high = ranges[stat]
                    high = {'mild': high // 3, 'normal': high, 'wild': high * 2}[self.strength]
                    new.append((stat, self.dice.small(low, high)))
                if self.strength == 'wild' and self.dice.next() < 0.25:
                    new.append((56, -self.dice.between(50, 100)))
                place = record.fields.index(lines[0])
                record.fields = [f for f in record.fields if _low(f) != 0x200B]
                record.fields[place:place] = [Field(lines[0].tag, (lines[0].value[0], stat, much)) for stat, much in new]
                done[script] = [f.value[1:] for f in lines], new
            if done[script]:
                old, new = done[script]
                words = ['%s%s' % (STATS[s], _wide(n)) for s, n in new]
                self._describe(self.old.records[key].number, words)
                self.tell('equipment', self.old.names[key], '、'.join('%s%+d' % (STATS.get(s, '能力 %d' % s), n) for s, n in old), '、'.join('%s%+d' % (STATS[s], n) for s, n in new))

    def medicine(self):
        cures = self._cures()
        seen = set()
        for thing in POOL:
            key = 'thing:%d' % thing
            kind, normal, battle = self.value(key, 8), self.value(key, 1), self.value(key, 2)
            a, b = 'script:%s' % normal, 'script:%s' % battle
            if kind is None or kind > 4 or a not in self.old.records or b not in self.old.records or a in seen or b in seen:
                continue
            on_map = [f for f in self.old.records[a].fields if _low(f) == 0x200B]
            in_fight = [f for f in self.old.records[b].fields if _low(f) == 0x2015]
            if not on_map or not in_fight or any(f.value[1] not in (17, 23) for f in on_map) or any(f.value[0] not in (0, 68) for f in in_fight):
                continue
            seen |= {a, b}
            low, high = {'mild': (10, 300), 'normal': (10, 999), 'wild': (1, 1999)}[self.strength]
            much = self.dice.between(low, high)
            now = {f.value[1] for f in on_map}
            kinds = now if self.strength == 'mild' else self.dice.pick([{17}, {23}, {17, 23}])
            self._swap(a, 0x200B, [(on_map[0].value[0], k, much) for k in sorted(kinds)])
            self._swap(b, 0x2015, [({17: 0, 23: 68}[k], much) for k in sorted(kinds)])
            words = [{17: '體力', 23: '真氣'}[k] for k in sorted(kinds)]
            words = [''.join(words) + _wide(much)]
            chance = {'mild': 0, 'normal': 0.25, 'wild': 0.5}[self.strength]
            has = [f.value[1] for f in self.old.records[b].fields if _low(f) == 0x2011 and f.value[0] == ONE and f.value[2] == 0 and f.value[1] in POISONS]
            if self.dice.next() < chance:
                more = self.dice.shuffled([p for p in POISONS if p not in has])[:self.dice.between(1, 2)]
                for poison in more:
                    self.record(b).fields.extend(f.copy() for f in cures[poison])
                has += more
            if has:
                words.append('戰鬥中可解' + '、'.join(POISONS[p] for p in sorted(has)))
            self._describe(thing, words)
            self.tell('medicine', self.name(thing), '%s %d' % ('、'.join({17: '體力', 23: '真氣'}[k] for k in sorted(now)), on_map[0].value[2]), '，'.join(words))

    def _cures(self):
        """{poison: the steps that take it away}, from 鬼枯籐."""
        fields, out = self.old.records['script:%d' % self.value('thing:4208', 2)].fields, {}
        for n, field in enumerate(fields):
            if _low(field) == 0x2011 and field.value[0] == ONE and field.value[1] in POISONS:
                out[field.value[1]] = [field] + [f for f in fields[n + 1:n + 2] if _low(f) == 0x2017]
        return out

    def _swap(self, key, low, values):
        record = self.record(key)
        lines = [f for f in record.fields if _low(f) == low]
        place = record.fields.index(lines[0])
        record.fields = [f for f in record.fields if _low(f) != low]
        record.fields[place:place] = [Field(lines[0].tag, v) for v in values]

    def brewing(self):
        pool = [t for t in POOL if t not in EGGS]
        record = self.record('script:77777')
        order = [f for f in record.fields if _low(f) == 0x204D and f.value[1] not in (GUIDE, WORM, 3903, 3904, KING)]
        for field in record.fields:
            if _low(field) == 0x204F:
                new = self.dice.pick(pool)
                self.tell('brewing', '蠱卵 %d' % (field.value[0]), self.name(field.value[1]), self.name(new))
                field.value = field.value[:1] + (new,) + field.value[2:]
        for field, new in zip(order, self.dice.shuffled([f.value[1] for f in order])):
            self.tell('brewing', '原本煉出%s的配方' % self.name(field.value[1]), self.name(field.value[1]), self.name(new))
            field.value = field.value[:1] + (new,) + field.value[2:]

    # --- spells
    def skills(self):
        heroes = (2000, 2001, 2002, 2003, 2004, 2009)
        pool = {h: self.dice.shuffled([s for s in SPELLS if h in ONLY.get(s, (h,))]) for h in heroes}
        for hero in heroes:
            record, count = self.record('person:%d' % hero), 0
            for field in self.entry(record, 220):
                old = field.value[1]
                if hero == 2000 and old == NO_STEAL:
                    new = STEAL
                    pool[hero].remove(new)
                elif count >= START_SPELLS.get(hero, 99):
                    record.fields.remove(field)
                    self.tell('skills', self.old.names['person:%d' % hero] + '一開始', self.name(old), '沒有')
                    continue
                else:
                    new = pool[hero].pop()
                count += 1
                field.value = 220, new
                self.tell('skills', self.old.names['person:%d' % hero] + '一開始', self.name(old), self.name(new))
        for key, step in self._level_records():
            number = self.old.records[key].number
            hero = 2000 + (number - 200000) // 100
            if hero not in pool:
                continue
            record = self.record(key)
            record.fields = [f for f in record.fields if not (_low(f) == 0x1001 and f.value[0] == 220)]
            if step < 60 and step % 3 == 0:
                new = pool[hero].pop()
                record.fields.append(Field(0x7F201001, (220, new)))
                self.tell('skills', names.title(record, ''), '、'.join(self.name(f.value[1]) for f in self.entry(self.old.records[key], 220)) or '沒有', self.name(new))
        taught = {}
        for key in self.keys('script', 'gmagic'):
            for place, field in enumerate(self.old.records[key].fields):
                if _low(field) == 0x2045 and pool.get(field.value[0]):
                    hero, old = field.value
                    new = pool[hero].pop()
                    self.record(key).fields[place].value = hero, new
                    taught.setdefault(self.old.records[key].number, {})[old] = new
                    self.tell('skills', '%s在劇情中學會' % self.old.names['person:%d' % hero], self.name(old), self.name(new))
        for key in self.keys('event'):              # the notices "... learns ..." of these scripts
            runs = [f.value[0] for f in self.old.records[key].fields if f.tag == story.MARK + story.START_FIGHT and f.value[0] in taught]
            for old, new in {o: n for r in runs for o, n in taught[r].items()}.items():
                for place, field in enumerate(self.old.records[key].fields):
                    if field.tag in (story.MARK + 90, story.MARK + 6) and self.name(old) in field.value:
                        now = self.record(key).fields[place]
                        now.value = now.value.replace(self.name(old), self.name(new))
        for thing in (6301, 6302, 6305):            # 爆炸蠱, 萬蠱蝕天, 三屍咒 use up no 蠱
            script = 'script:%s' % self.value('thing:%d' % thing, 2)
            if script in self.old.records:
                for field in self.record(script).fields:
                    if _low(field) == 0x2041 and field.value[0] == 3601:
                        field.value = 3601, 0

    def power(self):
        cost, hit = {'mild': ((5, 60), (5, 60)), 'normal': ((5, 99), (5, 100)), 'wild': ((1, 99), (1, 200))}[self.strength]
        seen = set()
        for spell in SPELLS:
            key = 'thing:%d' % spell
            script, kind, mp = 'script:%s' % self.value(key, 2), self.value(key, 8), self.value(key, 5)
            if script not in self.old.records or not (kind or 0) >> 1 & 1 or (mp or 0) <= 1 or script in seen:
                continue
            hits = [f for f in self.old.records[script].fields if _low(f) == 0x2015 and f.value[1] < 0]
            if not hits:
                continue
            seen.add(script)
            new = self.dice.small(*cost)
            for field in self.entry(self.record(key), 5, 1):
                field.value = 5, new
            now = []
            for field in self.record(script).fields:
                if _low(field) == 0x2015 and field.value[1] < 0:
                    field.value = field.value[0], -self.dice.small(*hit)
                    now.append(-field.value[1])
            self.tell('power', self.name(spell), 'MP %d，威力 %s' % (mp, '、'.join(str(-f.value[1]) for f in hits)), 'MP %d，威力 %s' % (new, '、'.join(map(str, now))))

    # --- what events give
    def gifts(self):
        by_script, script_of = {}, {}
        for key in self.keys('script', 'gmagic'):
            record = self.old.records[key]
            given = [f.value for f in record.fields if _low(f) == 0x2041]
            if 5000 <= record.number < 5300 and len(given) == 1 and given[0][1] == 1 and given[0][0] in POOL:
                by_script[record.number] = given[0][0]
                script_of.setdefault(given[0][0], record.number)
        through = [t for t in POOL if t in script_of]
        longer = {t: [n for n in map(self.name, POOL) if self.name(t) in n and n != self.name(t)] for t in POOL}
        for key in self.keys('event'):
            fields = self.old.records[key].fields
            given = [(n, f.value[0], f.value[1]) for n, f in enumerate(fields) if f.tag == story.MARK + story.GIFT]
            runs = [(n, by_script[f.value[0]]) for n, f in enumerate(fields) if f.tag == story.MARK + story.START_FIGHT and f.value[0] in by_script]
            taken = {t for _, t, count in given if count < 0}
            if len(given) + len(runs) > MOST_GIFTS or {t for _, t, _ in given} == {EARTH, GUIDE}:
                continue
            new, direct = {}, {t for _, t, count in given if count > 0}
            for thing in sorted(direct | {t for _, t in runs}):
                word = '寶劍' if self.old.records[key].number == 186 and thing == 3456 else self.name(thing)
                texts = [n for n, f in enumerate(fields) if isinstance(f.value, str) and word in f.value]
                notices = [n for n in texts if fields[n].tag in (story.MARK + 90, story.MARK + 6)]
                # a short name may be part of another word: then only the notice that ends with it is safe
                if len(word) == 1:
                    texts = notices = [n for n in notices if story.plain(fields[n].value).strip().endswith(word)]
                if thing in ASKED and self.old.records[key].number < CHESTS or thing not in POOL or thing in taken or not texts or any(o in fields[n].value for n in texts for o in longer[thing]):
                    continue
                by_run = any(t == thing for _, t in runs)
                now = self.dice.pick([t for t in (through if by_run else POOL) if t != thing])
                many = self.dice.between(2, 5) if not by_run and self.dice.next() < 0.25 and all(c == 1 for _, t, c in given if t == thing) else 1
                new[thing] = now, many, word, texts
            for thing, (now, many, word, texts) in new.items():
                record = self.record(key)
                for n, what, count in given:
                    if what == thing:
                        record.fields[n].value = (now, many if count == 1 else count) + tuple(record.fields[n].value[2:])
                for n, what in runs:
                    if what == thing:
                        record.fields[n].value = (script_of[now],) + tuple(record.fields[n].value[1:])
                mark = '\0%d\0' % thing             # so that a new name is not replaced again
                for n in texts:
                    record.fields[n].value = record.fields[n].value.replace(word, mark)
            for thing, (now, many, word, texts) in new.items():
                name = (COUNT[many] + '個' if many > 1 else '') + self.name(now)
                for n in texts:
                    record = self.record(key)
                    record.fields[n].value = record.fields[n].value.replace('\0%d\0' % thing, name)
                self.tell('gifts', names.title(self.old.records[key], ''), self.name(thing), name)
        self._luggage()

    def _luggage(self):
        new = [3903, 3904, 3906, GUIDE, KING]       # 3906 煉蠱皿
        for field in self.record('script:%d' % LUGGAGE).fields:
            if _low(field) == 0x2041 and field.value[0] in POOL and new:
                field.value = new.pop(), 1
        for field in self.record('event:%d' % LUGGAGE_EVENT).fields:
            if isinstance(field.value, str):
                for old, new in LUGGAGE_TEXTS.items():
                    field.value = field.value.replace(old, new)
        for thing in (GUIDE, 3903, 3904):                  # never used up
            for field in self.entry(self.record('thing:%d' % thing), 6, 1):
                field.value = 6, 65535
        for field in self.entry(self.record('thing:%d' % GUIDE), 8, 1):
            field.value = 8, field.value[1] & ~1    # cannot be sold: where it finds no way out the program gives one back, so one more each time
        self.tell('gifts', '包袱', '玉鐲、繡花鞋、生鏽鐵劍、還神丹、金創藥', '金蠶王、引路蜂、煉蠱皿、驅魔香、十里香')


def is_random(database):
    """Files that an older randomizer already changed: its monsters give no experience."""
    return sum(f.value[1] for r in database.records.values() if r.kind == 'person' and r.file == 5
               for f in r.fields if _low(f) == 0x1001 and f.value[0] == 190) < 50000


def apply(database, wanted):
    """(Database with the random game, [(group, where, before, after)], check number of the result)"""
    wanted = settings(wanted['seed'], wanted['strength'], wanted['groups'])
    changed, told = Randomizer(database, wanted).run()
    check = zlib.crc32(repr([(k, [f.value for f in changed[k].fields]) for k in sorted(changed)]).encode('utf-8'))
    return Database(database.build(changed)), told, check
