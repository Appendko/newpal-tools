"""The list of edits, the mod file, and the changed files made from them.

A change is {(record key, field place, value number or None for text): new value}. Places count the original fields.
Lists that may grow (what a shop sells, the monsters of a fight) are kept apart: {record key: new list}; see lists.py.
"""
import json

from . import copies, lists, names, places, randomize, steps, story
from .files import BadFile, Database

FORMAT = 'newpal-mod'
VERSION = 1
LOW, HIGH = -(1 << 31), (1 << 31) - 1


class BadChange(Exception):
    """An edit that must not be made. The text is meant for the user."""


class Changes:
    def __init__(self, database):
        self.root = self.ground = database                  # ground: the original, or the random game made from it
        self.random, self.told = None, []                   # settings of the randomizer, and what it did; see randomize.py
        self.edits, self.lists, self.plans = {}, {}, {}     # plans: {event key: order of its steps}, see steps.py
        self.copies = {}                                    # new things {number: (old number, number of its picture)}, see copies.py
        self._stand_on(database)
        self.about = {'name': '', 'author': '', 'note': ''}

    def _stand_on(self, database):
        self.base = database
        self.steps = steps.Steps(database)
        self.steps.name = lambda thing: self.name('thing:%d' % thing)
        self.reader = lists.Lists(database)
        self.list_kinds = {k: kind for k, kind in ((k, self.reader.kind(r)) for k, r in database.records.items()) if kind}

    # --- new things
    def _set_copies(self, wanted):
        self._stand_on(Database(copies.add(self.ground.data, wanted)) if wanted else self.ground)
        self.copies = wanted

    # --- the random game under all edits
    def set_random(self, wanted, check=None):
        """Make another random game (None: the original again). The edits are made again on top. Returns the problems."""
        if wanted is not None:
            try:
                if wanted.get('rules', randomize.RULES) != randomize.RULES:
                    raise BadChange('這個種子是用另一版的規則做的，請用同一版的工具')
                wanted = randomize.settings(wanted.get('seed'), wanted.get('strength'), wanted.get('groups'))
            except randomize.BadSettings as error:
                raise BadChange(str(error))
            if randomize.is_random(self.root):
                raise BadChange('這套檔案已經用別的工具隨機過了（怪物沒有經驗值）。請先換回原始檔')
        mine, self.random = None, None
        if self.count():
            mine = self.to_json()
        self.clear()
        self.ground, self.told, problems = self.root, [], []
        if wanted is not None:
            self.ground, self.told, made = randomize.apply(self.root, wanted)
            self.random = {**wanted, 'check': made}
            if check is not None and check != made:
                problems.append('隨機：同一個種子在這套檔案做出的遊戲和作者的不同（遊戲版本不一樣？）')
        self._stand_on(self.ground)
        return problems + (self.load_json(mine) if mine else [])

    def _check_copy(self, number, old, picture):
        source = self.ground.records.get('thing:%s' % old)
        if type(number) is not int or type(old) is not int or type(picture) is not int or source is None:
            raise BadChange('沒有這個道具或法術')
        if names.group(source) == 'item' and not copies.has_picture(self.root.data, picture):
            raise BadChange('沒有編號 %d 的圖' % picture)

    def copy(self, key):
        """Make a new thing like this one. Returns its key."""
        if key not in self.base.records or self.base.records[key].kind != 'thing':
            raise BadChange('只有道具和法術可以新增')
        number = self.base.records[key].number
        old, picture = self.copies.get(number, (number, number))
        if len(self.copies) >= copies.MOST:
            raise BadChange('最多新增 %d 個' % copies.MOST)
        try:
            new = copies.free(self.base, old)
        except copies.NoCopy as error:
            raise BadChange(str(error))
        self._set_copies({**self.copies, new: (old, picture)})
        for (owner, place, value), now in list(self.edits.items()):       # a changed thing is copied as it is now
            if owner == key:
                if copies.is_weapon(new) and copies.is_who(self.base.records[key].fields[place]):
                    now &= ~copies.OTHERS
                self.edits['thing:%d' % new, place, value] = now
        return 'thing:%d' % new

    def set_picture(self, key, picture):
        number = self.base.records[key].number if key in self.base.records else None
        if number not in self.copies or names.group(self.base.records[key]) != 'item':
            raise BadChange('只有新增的道具可以換圖')
        self._check_copy(number, self.copies[number][0], picture)
        self._set_copies({**self.copies, number: (self.copies[number][0], picture)})

    def _used(self, number):
        """A record whose edits need this new thing, or None."""
        for (key, place, value), new in self.edits.items():
            if new == number and key != 'thing:%d' % number and self._meaning(key, place, value)[1][2] in ('thing', 'spell'):
                return key
        for key, entries in self.lists.items():
            if self.list_kinds[key] == 'shop' and number in entries:
                return key
        return next((key for key, plan in self.plans.items() for e in plan if type(e) is list and (e[0] == 'give' and e[1] == number or e[0] == 'learn' and e[2] == number)), None)

    def drop_copy(self, key):
        number = self.base.records[key].number if key in self.base.records else None
        if number not in self.copies:
            raise BadChange('這不是新增的')
        used = self._used(number)
        if used:
            raise BadChange('還有地方用到它：%s。請先改掉那裡' % self.name(used))
        for edit in [e for e in self.edits if e[0] == key]:
            del self.edits[edit]
        self._set_copies({n: c for n, c in self.copies.items() if n != number})

    # --- reading
    def count(self):
        return (self.random is not None) + len(self.copies) + len(self.edits) + len(self.lists) + len(self.plans)

    def edited(self):
        return {key for key, _, _ in self.edits} | set(self.lists) | set(self.plans) | {'thing:%d' % n for n in self.copies}

    def record(self, key, grown=True):
        """The record with the edits in it. grown=False: without the changed list, so that every field keeps its place."""
        if key not in self.base.records:
            raise BadChange('沒有這筆資料：%s' % key)
        record = self.base.records[key].copy()
        for (owner, place, value), new in self.edits.items():
            if owner == key:
                field = record.fields[place]
                if value is None:
                    field.value = new
                else:
                    numbers = list(field.value)
                    numbers[value] = new
                    field.value = tuple(numbers)
        if grown and key in self.lists:
            record = self.reader.write(record, self.lists[key])
        if grown and key in self.plans:
            record = self.steps.write(record, self.plans[key])
        return record

    def records(self):
        changed = self.edited()
        return {k: self.record(k) if k in changed else r for k, r in self.base.records.items()}

    def name(self, key):
        record = self.base.records.get(key)
        if record is None:
            return key
        texts = [new for (k, place, value), new in self.edits.items()
                 if k == key and value is None and record.fields[place].tag & 0xFFFF == 0xF000]
        return names.title(record, texts[0] if texts else self.base.names.get(key, ''))

    def _meaning(self, key, place, value):
        record = self.base.records.get(key)
        if record is None:
            raise BadChange('沒有這筆資料：%s' % key)
        if not isinstance(place, int) or isinstance(place, bool) or not 0 < place < len(record.fields):
            raise BadChange('沒有這個欄位')
        for entry in names.describe(record, place):
            if entry[0] == value:
                return record, entry
        raise BadChange('沒有這個欄位')

    def original(self, key, place, value):
        field = self.base.records[key].fields[place]
        return field.value if value is None else field.value[value]

    # --- editing
    def check(self, key, place, value, new):
        """Raise BadChange if the new value is not allowed."""
        record, (_, label, kind, _, _) = self._meaning(key, place, value)
        if kind is None:
            raise BadChange('「%s」還不清楚意思，不能修改' % label)
        if kind == 'text':
            if not isinstance(new, str) or not new.strip():
                raise BadChange('文字不能是空的')
            if record.kind == 'event':
                self._check_story(new)
                return
            if len(new) > 500 or any(ord(c) < 32 for c in new) or '%' in new:
                raise BadChange('文字太長，或有不能用的字元（例如 %）')
            try:
                new.encode('cp950')
            except UnicodeEncodeError as error:
                raise BadChange('「%s」不在 Big5 裡，遊戲無法顯示' % new[error.start])
            if names.group(record) == 'item' and record.fields[place].tag & 0xFFFF == 0xF000 and len(new.encode('cp950')) > names.ITEM_NAME:
                raise BadChange('道具名字最多 5 個中文字（或 10 個英數字）。再長的話，DVD 版打開道具畫面時會當掉，Steam 版會排版錯位')
            return
        if not isinstance(new, int) or isinstance(new, bool) or not LOW <= new <= HIGH:
            raise BadChange('「%s」要填整數' % label)
        if abs(new) >= 0x7E000000:
            raise BadChange('數字太大')
        if record.kind == 'event' and kind == 'num' and not 1 <= abs(new) <= 99:
            raise BadChange('數量要在 1 到 99 之間')
        if record.kind == 'thing' and record.number in self.copies and copies.is_weapon(record.number) and copies.is_who(record.fields[place]) and new & copies.OTHERS:
            raise BadChange('新增的武器只能給李逍遙。別人拿了，戰鬥中會變成李逍遙的樣子')
        if record.kind in ('role', 'scene'):
            self._check_place(key, record.fields[place].tag & 0xFF, kind, new)
            return
        if kind == 'money':
            if not 0 <= new <= story.MOST_MONEY:
                raise BadChange('錢要在 0 到 %d 之間。再大的數字遊戲會讀成負的' % story.MOST_MONEY)
            return
        if kind in ('fight', 'shop', 'run'):
            other = self.base.records.get('script:%d' % new)
            if other is None or (self.list_kinds.get(other.key) != kind if kind != 'run' else other.key in self.list_kinds or not 5000 <= new < 8000):
                raise BadChange({'fight': '沒有第 %d 場戰鬥', 'shop': '沒有第 %d 間商店', 'run': '腳本 %d 不能在這裡用'}[kind] % new)
            return
        if record.kind == 'event' and new in names.NONE:
            raise BadChange('這裡一定要有東西')
        if kind in ('script', 'thing', 'spell') and new not in names.NONE:
            other = self.base.records.get(('script:%d' if kind == 'script' else 'thing:%d') % new)
            if other is None:
                raise BadChange('沒有編號 %d 的%s' % (new, '腳本' if kind == 'script' else '東西'))
            if kind == 'spell' and names.group(other) != 'spell':
                raise BadChange('%d 不是法術' % new)
            if kind == 'thing' and names.group(other) != 'item':
                raise BadChange('%d 不是道具' % new)
        if kind == 'kind' and new not in names.DAMAGE:
            raise BadChange('沒有傷害類型 %d' % new)

    def _check_place(self, key, word, kind, new):
        base = self.base.places
        if kind == 'pose':
            now = self._pose(key)
            fit = sorted({p[word - places.LOOK] for p in base.poses if p[0] == now[0] and (word == places.MOVE or p[1] == now[1])})
            if new not in fit:
                raise BadChange('這個外形在原版只有：%s。其他的沒有圖，遊戲會跳出錯誤' % '、'.join(map(str, fit)))
        if kind == 'event' and new and 'event:%d' % new not in self.base.records:
            raise BadChange('沒有事件 %d' % new)
        if kind == 'look' and new not in base.looks:
            raise BadChange('原版的地圖上沒有人用外形 %d' % new)
        if kind == 'path' and new not in base.paths:
            raise BadChange('沒有路線 %d' % new)
        most = {places.X: places.FAR[0], places.Y: places.FAR[1]}.get(word, 0xFFFF)
        if not 0 <= new <= most:
            raise BadChange('要在 0 到 %d 之間' % most)

    def _pose(self, key):
        return tuple(f.value[0] for f in self.record(key).fields[1 + places.LOOK:2 + places.FACE])

    def _check_story(self, new):
        rest = story.CODES.sub('', new)
        if '%' in rest or any(ord(c) < 32 for c in rest):
            raise BadChange('% 只能用在 %N（換行）、%C5（顏色）這類記號')
        try:
            size = len(new.encode('cp950'))
        except UnicodeEncodeError as error:
            raise BadChange('「%s」不在 Big5 裡，遊戲無法顯示' % new[error.start])
        if size > story.LONGEST:
            raise BadChange('文字太長（最多 %d 位元組，一個中文字算 2）' % story.LONGEST)

    def _follow(self, key, place, value, new):
        """Edits that belong to this one: {(place, value number): new value}. A gift and the text 「得到…」 before it; a price and
        the check before it whether the money is enough."""
        if key.startswith('role:') and place - 1 in (places.LOOK, places.MOVE):
            now = list(self._pose(key))
            now[place - 1 - places.LOOK] = new
            fit = self.base.places.pose(*now)
            return {(1 + places.LOOK + n, 0): fit[n] for n in range(place - places.LOOK, 3) if fit[n] != now[n]}
        if not key.startswith('event:') or value is None:
            return {}
        fields = self.base.records[key].fields
        tag, old = fields[place].tag, fields[place].value
        for near in range(place - 1, max(0, place - 5), -1):
            other = fields[near]
            if tag == story.MARK + story.GIFT and value == 0 and isinstance(other.value, str):
                name = self.base.names.get('thing:%d' % old[0])
                if name and other.tag in (story.MARK + 90, story.MARK + 6) and other.value.endswith(name):
                    return {(near, None): other.value[:-len(name)] + self.name('thing:%d' % new)}
                return {}
            if tag == story.MONEY + story.PAY and other.tag == story.MONEY + story.SHORT:
                return {(near, 1): max(new - 1, 0)} if other.value[1] == old[1] - 1 else {}
        return {}

    def set(self, key, place, value, new, pair=True):
        """Make one edit. The original value takes the edit away. With `pair`, max HP also sets HP (and MP)."""
        self.check(key, place, value, new)
        others = self._follow(key, place, value, new) if pair else {}
        if new == self.original(key, place, value):
            self.edits.pop((key, place, value), None)
        else:
            self.edits[(key, place, value)] = new
        for (near, part), other in others.items():
            self.set(key, near, part, other, pair=False)
        partner = self.partner(key, place) if pair else None
        if partner is not None:
            self.set(key, partner, 1, new, pair=False)

    def partner(self, key, place):
        """Place of HP for max HP, and of MP for max MP, when both start equal."""
        record = self.base.records[key]
        field = record.fields[place]
        if names.group(record) not in ('hero', 'monster') or field.tag & 0xFFFF != 0x1001:
            return None
        other = names.PAIRS.get(field.value[0])
        for number, entry in enumerate(record.fields):
            if other is not None and entry.tag & 0xFFFF == 0x1001 and entry.value[0] == other and entry.value[1] == field.value[1]:
                return number
        return None

    def undo(self, key, place, value):
        if value == 'list':
            self.lists.pop(key, None)
        elif value == 'plan':
            self.plans.pop(key, None)
        elif value == 'copy':
            self.drop_copy(key)
        elif value == 'random':
            self.set_random(None)
        else:
            if key.startswith('role:') and place - 1 in (places.LOOK, places.MOVE, places.FACE):     # these three only fit together
                for word in (places.LOOK, places.MOVE, places.FACE):
                    self.edits.pop((key, word + 1, 0), None)
                return
            new = self.edits.pop((key, place, value), None)
            for (near, part), other in (self._follow(key, place, value, new) if new is not None else {}).items():
                if self.edits.get((key, near, part)) == other:
                    del self.edits[(key, near, part)]

    def clear(self):
        self.edits.clear()
        self.lists.clear()
        self.plans.clear()
        if self.copies or self.random:
            self.random, self.told, self.ground = None, [], self.root
            self._set_copies({})

    # --- steps of an event
    def plan(self, key):
        return [list(e) if isinstance(e, list) else e for e in self.plans.get(key) or self.steps.original(key)]

    def check_step(self, step):
        """A new unit: [kind, values...]"""
        kind, values = step[0] if step else None, step[1:]
        if kind not in steps.NEW or len(values) != (2 if kind in ('give', 'learn') else 1):
            raise BadChange('步驟的內容不對')
        if kind in ('say', 'notice'):
            if not isinstance(values[0], str) or not values[0].strip():
                raise BadChange('文字不能是空的')
            if '%B' in values[0]:
                raise BadChange('%B 是選項，不能用在新的步驟')
            self._check_story(values[0])
            if story.lines(values[0]) > (story.MOST_LINES if kind == 'say' else 1):
                raise BadChange('文字太長：說話最多 %d 行，訊息最多 1 行（16 個中文字）' % story.MOST_LINES)
            return
        if any(type(v) is not int for v in values):
            raise BadChange('要填整數')
        new = values[0]
        if kind == 'learn':
            other = self.base.records.get('thing:%d' % values[1])
            if new not in steps.HEROES:
                raise BadChange('沒有這個主角')
            if other is None or names.group(other) != 'spell':
                raise BadChange('%d 不是法術' % values[1])
        elif kind == 'give':
            other = self.base.records.get('thing:%d' % new)
            if other is None or names.group(other) != 'item' or not self.name(other.key):
                raise BadChange('沒有編號 %d 的道具' % new)
            if not 1 <= values[1] <= 99:
                raise BadChange('數量要在 1 到 99 之間')
        elif kind == 'money' and not 1 <= new <= story.MOST_MONEY:
            raise BadChange('錢要在 1 到 %d 之間' % story.MOST_MONEY)
        elif kind in ('fight', 'shop') and self.list_kinds.get('script:%d' % new) != kind:
            raise BadChange('沒有第 %d %s' % (new, '場戰鬥' if kind == 'fight' else '間商店'))
        elif kind == 'wait' and not 1 <= new <= 10000:
            raise BadChange('時間要在 1 到 10000 毫秒之間')
        elif kind == 'sound' and new not in self.steps.sounds:
            raise BadChange('原版的劇情沒有用過音效 %d' % new)

    def set_plan(self, key, plan):
        record = self.base.records.get(key)
        if record is None or record.kind != 'event':
            raise BadChange('這筆資料沒有步驟')
        problem = self.steps.problem(key, plan)
        for step in plan if problem is None or type(plan) is list else ():
            if type(step) is list:
                self.check_step(step)
        if problem is None:
            problem = self.steps.too_long(key, plan)
        if problem:
            raise BadChange(problem)
        if plan == self.steps.original(key):
            self.plans.pop(key, None)
        else:
            self.plans[key] = [list(e) if isinstance(e, list) else e for e in plan]

    def step_words(self, step):
        """A new unit in words."""
        kind, value = step[0], step[1]
        if kind in ('say', 'notice'):
            words = story.plain(value)
        elif kind == 'give':
            words = '%s × %d' % (self.name('thing:%d' % value), step[2])
        elif kind == 'learn':
            words = '%s：%s' % (steps.HEROES[value], self.name('thing:%d' % step[2]))
        else:
            words = {'money': '%d 錢', 'wait': '%d 毫秒'}.get(kind, '%d') % value
        return '%s：%s' % (steps.NEW[kind], words)

    def plan_words(self, key):
        plan, old = self.plans[key], self.steps.original(key)
        mine, out = [e for e in plan if type(e) is int], []
        added, gone = [self.step_words(e) for e in plan if type(e) is list], len(old) - len(mine)
        if added:
            out.append('加上 ' + '、'.join(added[:4]) + ('…共 %d 個' % len(added) if len(added) > 4 else ''))
        if gone:
            out.append('拿掉 %d 個步驟' % gone)
        if mine != sorted(mine):
            out.append('換了順序')
        return '；'.join(out)

    # --- lists
    def entries(self, key, original=False):
        """The list of a shop or a fight, as lists.py reads it."""
        if not original and key in self.lists:
            return [list(e) if isinstance(e, list) else e for e in self.lists[key]]
        return self.reader.read(self.base.records[key])

    def check_list(self, key, entries):
        kind = self.list_kinds.get(key)
        if kind is None:
            raise BadChange('這筆資料沒有可以增減的清單')
        if not isinstance(entries, list) or not entries:
            raise BadChange('清單不能是空的')
        if kind == 'shop':
            if len(entries) > lists.SHOP_MOST:
                raise BadChange('一間商店最多 %d 種東西（原版最長的清單）' % lists.SHOP_MOST)
            for thing in entries:
                other = self.base.records.get('thing:%d' % thing) if type(thing) is int else None
                if other is None or names.group(other) != 'item':
                    raise BadChange('沒有編號 %s 的道具' % thing)
            return
        used, spots = set(), self.reader.spots(self.base.records[key])
        for entry in entries:
            if not isinstance(entry, list) or len(entry) != 2 or any(type(n) is not int for n in entry):
                raise BadChange('清單的內容不對')
            monster, place = entry
            if 'person:%d' % monster not in self.base.records or names.group(self.base.records['person:%d' % monster]) != 'monster':
                raise BadChange('沒有編號 %d 的怪物' % monster)
            if place not in lists.PLACES or (spots and place not in spots):
                raise BadChange('沒有位置 %d' % place)
            if place in used:
                raise BadChange('位置 %d 放了兩隻怪物' % place)
            used.add(place)

    def set_list(self, key, entries):
        self.check_list(key, entries)
        if entries == self.entries(key, original=True):
            self.lists.pop(key, None)
        else:
            self.lists[key] = [list(e) if isinstance(e, list) else e for e in entries]

    def in_words(self, key, entries):
        if self.list_kinds[key] == 'shop':
            return '、'.join(self.name('thing:%d' % n) for n in entries)
        return '、'.join('%s（位置 %d）' % (self.name('person:%d' % m), p) for m, p in entries)

    def listing(self):
        """Every edit in words, in file order."""
        order = {k: n for n, k in enumerate(self.base.records)}
        out = [{'key': 'random', 'place': None, 'value': 'random', 'name': '隨機', 'type': 'random', 'label': '種子', 'old': '原版', 'new': self.random['seed']}] if self.random else []
        out += [{'key': 'thing:%d' % n, 'place': None, 'value': 'copy', 'name': self.name('thing:%d' % n), 'type': 'copy', 'label': '新增', 'old': '', 'new': '和%s一樣' % self.name('thing:%d' % old)}
               for n, (old, _) in self.copies.items()]
        for (key, place, value), new in sorted(self.edits.items(), key=lambda e: (order[e[0][0]], e[0][1], e[0][2] or 0)):
            _, (_, label, kind, _, flip) = self._meaning(key, place, value)
            old = self.original(key, place, value)
            out.append({'key': key, 'place': place, 'value': value, 'name': self.name(key), 'label': label,
                        'old': -old if flip else old, 'new': -new if flip else new, 'type': kind})
        for key in sorted(self.lists, key=order.get):
            out.append({'key': key, 'place': None, 'value': 'list', 'name': self.name(key), 'type': 'list',
                        'label': '賣的東西' if self.list_kinds[key] == 'shop' else '怪物',
                        'old': self.in_words(key, self.entries(key, original=True)), 'new': self.in_words(key, self.lists[key])})
        for key in sorted(self.plans, key=order.get):
            out.append({'key': key, 'place': None, 'value': 'plan', 'name': self.name(key), 'type': 'plan', 'label': '步驟', 'old': '原本的順序', 'new': self.plan_words(key)})
        return out

    # --- mod file
    def to_json(self):
        rows = [{'record': key, 'field': place, 'value': value, 'what': '%s：%s' % (self.name(key), self._meaning(key, place, value)[1][1]),
                 'old': self.original(key, place, value), 'new': new}
                for key, place, value, new in ((r['key'], r['place'], r['value'], self.edits[(r['key'], r['place'], r['value'])]) for r in self.listing() if r['type'] not in ('list', 'plan', 'copy', 'random'))]
        rows = [{'record': 'thing:%d' % n, 'copy': old, 'picture': picture, 'what': self.name('thing:%d' % n)} for n, (old, picture) in self.copies.items()] + rows
        if self.random:
            rows.insert(0, {'random': self.random, 'what': '隨機：種子 %s' % self.random['seed']})
        rows += [{'record': key, 'list': self.list_kinds[key], 'what': self.name(key), 'old': self.entries(key, original=True), 'new': new}
                 for key, new in self.lists.items()]
        rows += [{'record': key, 'plan': new, 'old': self.steps.print(key), 'what': self.name(key)} for key, new in self.plans.items()]
        return json.dumps({'format': FORMAT, 'version': VERSION, **self.about, 'changes': rows}, ensure_ascii=False, indent=1)

    def load_json(self, text):
        """Add the changes of a mod file. Returns the problems: [text]. Changes that do not fit are left out."""
        try:
            data = json.loads(text)
        except ValueError:
            raise BadChange('這不是模組檔')
        if not isinstance(data, dict) or data.get('format') != FORMAT or not isinstance(data.get('changes'), list):
            raise BadChange('這不是模組檔')
        if data.get('version') != VERSION:
            raise BadChange('這個模組檔的版本太新，請更新工具')
        problems = []
        for row in [r for r in data['changes'] if isinstance(r, dict) and 'random' in r]:
            try:
                if not isinstance(row['random'], dict):
                    raise BadChange('內容不完整')
                problems += self.set_random({k: v for k, v in row['random'].items() if k != 'check'}, row['random'].get('check'))
            except BadChange as error:
                problems.append('隨機：%s，已略過' % error)
        wanted = dict(self.copies)
        for row in [r for r in data['changes'] if isinstance(r, dict) and 'copy' in r]:
            try:
                number, old, picture = int(row['record'].split(':')[1]), row['copy'], row['picture']
                self._check_copy(number, old, picture)
                if wanted.get(number, (old, picture)) != (old, picture) or number not in wanted and number not in copies.choices(self.ground, old):
                    raise BadChange('編號 %d 不能用' % number)
                wanted[number] = old, picture
            except (BadChange, copies.NoCopy) as error:
                problems.append('%s：%s，已略過' % (row.get('what', '?'), error))
            except (KeyError, TypeError, ValueError, AttributeError, IndexError):
                problems.append('%s：內容不完整，已略過' % row.get('what', '?'))
        if wanted != self.copies:
            self._set_copies(wanted)
        for row in data['changes']:
            if isinstance(row, dict) and ('copy' in row or 'random' in row):
                continue
            what = row.get('what', '?') if isinstance(row, dict) else '?'
            try:
                if 'plan' in row:
                    key, new = row['record'], row['plan']
                    if 'event:' not in key or key not in self.base.records or self.steps.print(key) != row['old']:
                        raise BadChange('原本的步驟不同')
                    before = self.plans.get(key)
                    self.set_plan(key, new)
                    if before is not None and before != new:
                        problems.append('%s：蓋掉了先前的修改' % what)
                    continue
                if 'list' in row:
                    key, old, new = row['record'], row['old'], row['new']
                    if self.list_kinds.get(key) != row['list']:
                        raise BadChange('這裡沒有這種清單')
                    if self.entries(key, original=True) != old:
                        raise BadChange('原本的清單不同')
                    before = self.lists.get(key)
                    self.set_list(key, new)
                    if before is not None and before != new:
                        problems.append('%s：蓋掉了先前的修改' % what)
                    continue
                key, place, value, old, new = (row[k] for k in ('record', 'field', 'value', 'old', 'new'))
                self._meaning(key, place, value)
                if self.original(key, place, value) != old:
                    raise BadChange('原本的值不同（檔案裡是 %s，模組以為是 %s）' % (self.original(key, place, value), old))
                before = self.edits.get((key, place, value))
                self.set(key, place, value, new, pair=False)
                if before is not None and before != new:
                    problems.append('%s：蓋掉了先前的修改' % what)
            except BadChange as error:
                problems.append('%s：%s，已略過' % (what, error))
            except (KeyError, TypeError):
                problems.append('%s：內容不完整，已略過' % what)
        for name in self.about:
            if isinstance(data.get(name), str):
                self.about[name] = data[name]
        return problems

    # --- files
    def build(self):
        """{file name: bytes} of all files, read again and compared before they are handed out."""
        wanted = {key: self.record(key) for key in self.edited()}
        out = self.base.build(wanted)
        again = Database(out)
        if list(again.records) != list(self.base.records):
            raise BadFile('the new files do not hold the same records')
        for key, record in again.records.items():
            expected = wanted.get(key, self.base.records[key])
            if [(f.tag, f.value) for f in record.fields] != [(f.tag, f.value) for f in expected.fields]:
                raise BadFile('record %s came out wrong' % key)
        return out
