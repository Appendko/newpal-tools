"""The order of an event: which commands may be taken out, moved or added, and where.

Only whole units move (a speech with its portrait, a notice, 得到…, a shop). Everything else is the skeleton: jumps, flags, walking,
who controls the hero. It always stays complete and in order, so an edit cannot cut the way to the end of an event.

Plan = list, in order. A number is the place of an original unit's first command in the record. A list is a new unit: [kind, values...].
"""
import struct
import zlib

from . import story
from .files import Field, Record

NEW = {'say': '說話', 'notice': '訊息', 'give': '給東西', 'money': '給錢', 'fight': '戰鬥', 'shop': '商店', 'wait': '停一下', 'sound': '音效', 'learn': '學會法術'}
HEROES = {2000: '李逍遙', 2001: '趙靈兒', 2002: '林月如', 2003: '阿奴'}
OPEN, CLOSED = 'open', 'closed'             # is the blue ground of the speeches on the screen?
GROUND = 9012                               # its picture
MOST_NEW = 60
RUN = 0x7000                                # the game reads 0x8000 bytes from the start of an event or jump (0x445BA7)
BEGIN, GOTO, CHOICE, FIGHT_FLED = 1026, 15, 41, 21
PREFIX = (7, 8, 9, 80, 104, 105, 160) + tuple(story.TEXT)       # these belong to the command after them
BONES = (None, 'show', 'hide', 'ask')           # units of the skeleton
SUFFIX = (14, 118, 139, 112, 217, 784, 67, CHOICE)              # these belong to the command before them


def _command(number, *values):
    return struct.pack('<H%dh' % len(values), number, *values)


def _text(number, head, text):
    return _command(number, *head) + text.encode('cp950') + b'%Q'


SHOW = _command(58, 0, 453, GROUND, 0)
HIDE = _command(118, 10000) + _command(784, GROUND, 0) + _command(67, 100)


def _say(text):
    return _command(118, 10000) + _command(80) + _text(4, (10000, 9011, 135, 345, 32, 10), text) + _command(14, 10000)


def _notice(text):
    wide = len(story.CODES.sub('', text).encode('cp950'))
    return (_command(8, -1) + _command(80) + _command(9) + _text(6, (-15, 9011, max(20, round(320 - wide * 5.5)), 209, 32, 2), '%K%S0%C6' + text)
            + _command(67, 1500) + _command(118, -15))


class Block:
    """Commands first to last (places in the record). kind None = skeleton."""
    def __init__(self, first, last, kind=None):
        self.first, self.last, self.kind = first, last, kind


class Steps:
    """Blocks, gaps and plans of the events of one Database."""

    def __init__(self, database):
        self.base, self.story, self._known = database, database.story, {}
        self.labels = {name: file.targets() for name, file in self.story.files.items()}
        self.sounds = {f.value[0] for r in database.records.values() if r.kind == 'event' for f in r.fields if f.tag == story.MARK + 59}

    # --- reading
    @staticmethod
    def number(field):
        number = field.tag - (story.MONEY if field.tag >= story.MONEY else story.MARK)
        return 0xFFFF if number == story.STOP else number

    def _unit(self, n, numbers, fields):
        """(length, kind) of the unit that starts with command n, or (1, None)."""
        def fits(*wanted):
            return tuple(numbers[n:n + len(wanted)]) == wanted
        if fits(118, 784, 67) and fields[n + 1].value[0] == GROUND:
            return 3, 'hide'
        if numbers[n] == 58 and fields[n].value[2] == GROUND:
            return 1, 'show'
        place, faces = n, []
        while True:                          # a speech; with portraits from the first that appears to the last that goes
            if numbers[place] == 216:
                faces.append(fields[place].value[0])
                place += 1
            elif tuple(numbers[place:place + 4]) == (118, 80, 4, 14):
                place += 4
                while numbers[place] == 217 and fields[place].value[0] in faces:
                    faces.remove(fields[place].value[0])
                    place += 1
                if not faces:
                    return (place - n + 1, 'ask') if numbers[place] == CHOICE else (place - n, 'say')
            else:
                break
        for wanted in ((8, 80, 9, 6, 67, 118),):
            if fits(*wanted):
                return 6, 'notice'
        for start in ((7, 8, 9, 59, 90, 59, 14), (7, 8, 9, 90, 59, 14)):
            if fits(*start):
                rest = n + len(start)
                if numbers[rest] == story.GIFT or numbers[rest] == story.START_FIGHT and 5000 <= fields[rest].value[0] < 8000:
                    return len(start) + 1, 'give'
                if tuple(numbers[rest:rest + 3]) == (779, 30, 779):
                    return len(start) + 3, 'money'
        if fits(779, 30, 779) and fields[n].value == (0, 0):
            return 3, 'money'
        if numbers[n] == story.GIFT:
            return 1, 'give'
        if numbers[n] == story.START_FIGHT and fields[n].value[0] >= 58000:
            return 1, 'shop'
        return {59: (1, 'sound'), 67: (1, 'wait')}.get(numbers[n], (1, None))

    def read(self, key):
        """(blocks, gaps). gaps[i] = what may come after the i-th block of the skeleton: OPEN, CLOSED, or None for nothing."""
        if key in self._known:
            return self._known[key]
        record = self.base.records[key]
        fields, numbers = record.fields, [None] + [self.number(f) for f in record.fields[1:]] + [None] * 8
        ats = [None] + [(name, at) for _, _, name, at in self.story.events[record.number]]
        blocks, place = [], 1
        while place < len(fields):
            size, kind = self._unit(place, numbers, fields)
            led = [n for n in range(place, place + size) if ats[n][1] in self.labels[ats[n][0]]]
            if led and kind:                 # a jump leads into it
                size, kind = (size, kind) if kind in BONES and led == [place] else (1, None)
            if place == 1 and kind not in BONES:
                size, kind = 1, None
            blocks.append(Block(place, place + size - 1, kind))
            place += size
        self._known[key] = blocks, self._gaps([b for b in blocks if b.kind in BONES], numbers, fields)
        for block in blocks:
            if block.kind in BONES:
                block.kind = None
        return self._known[key]

    def _gaps(self, bones, numbers, fields):
        ends = (0xFFFF, GOTO, CHOICE)
        back, state = [], None
        for bone in bones:
            number = numbers[bone.last]
            if number in (BEGIN,) + ends:
                state = None
            elif bone.kind or number == 784 and fields[bone.first].value[0] == GROUND:
                state = OPEN if bone.kind == 'show' else CLOSED
            elif number == 786:
                state = CLOSED
            back.append(state)
        ahead, state = [], None
        for bone in reversed(bones):
            ahead.append(state)
            number = numbers[bone.first]
            if bone.kind == 'ask':
                state = OPEN
            elif numbers[bone.last] in ends:
                state = None
            elif bone.kind or number == 784 and fields[bone.first].value[0] == GROUND:
                state = CLOSED if bone.kind == 'show' else OPEN
        ahead.reverse()
        used = any(b.kind for b in bones) or 784 in numbers
        gaps, money, faces, held = [], False, set(), False
        for n, bone in enumerate(bones):
            number, value = numbers[bone.last], fields[bone.last].value
            if number == story.PURSE:
                money = value == (0, 0)
            elif number == 216:
                faces.add(value[0])
            elif number == 217:
                faces.discard(value[0])
            elif number in (BEGIN, 0xFFFF):
                money, faces = False, set()
            held = number in PREFIX or held and number in SUFFIX and number not in (14, 139, 112)
            following = bones[n + 1] if n + 1 < len(bones) else None
            after = numbers[following.first] if following else None
            states = {s for s in (back[n], ahead[n]) if s} or ({CLOSED} if not used else set())
            bad = (money or faces or held or number in ends or after is None or not following.kind and after in SUFFIX or number == 118 and not bone.kind and after in PREFIX
                   or number == story.START_FIGHT and after == FIGHT_FLED or len(states) != 1)
            gaps.append(None if bad else states.pop())
        return gaps

    def original(self, key):
        return [b.first for b in self.read(key)[0]]

    def layout(self, key, plan):
        """[(gap state, entry, block or None)]: every entry with the gap it stands in (the gap after it for the skeleton)."""
        blocks, gaps = self.read(key)
        known, out, gap = {b.first: b for b in blocks}, [], -1
        for entry in plan:
            block = known.get(entry) if type(entry) is int else None
            gap += block is not None and block.kind is None
            out.append((gaps[gap] if gap >= 0 else None, entry, block, gap))
        return out

    # --- checking
    def problem(self, key, plan):
        """Why this plan is not allowed, or None."""
        blocks, gaps = self.read(key)
        if not isinstance(plan, list) or any(type(e) not in (int, list) for e in plan):
            return '步驟的內容不對'
        known = {b.first: b for b in blocks}
        mine = [e for e in plan if type(e) is int]
        if len(set(mine)) != len(mine) or not set(mine) <= set(known):
            return '步驟的內容不對'
        if [e for e in mine if known[e].kind is None] != [b.first for b in blocks if b.kind is None]:
            return '灰色的步驟是劇情的骨架，不能拿掉或換順序'
        if sum(type(e) is list for e in plan) > MOST_NEW:
            return '一個事件最多加 %d 個步驟' % MOST_NEW
        home = {entry: gap for _, entry, _, gap in self.layout(key, self.original(key)) if type(entry) is int}
        for state, entry, block, gap in self.layout(key, plan):
            if type(entry) is list:
                if state is None:
                    return '這個位置不能加東西'
            elif block.kind and gap != home[entry]:
                if state is None:
                    return '這個位置不能放東西'
                if block.kind not in ('sound', 'wait') and gaps[home[entry]] != state:
                    return '對話要放在對話之間，其他的要放在對話外面'
        for gap in {g for s, _, _, g in self.layout(key, plan) if s is None}:       # nothing may change its order there
            now = [e for _, e, _, g in self.layout(key, plan) if g == gap]
            if now != sorted(now):
                return '這個位置不能換順序'
        return None

    def print(self, key):
        """Short text that differs when the original event differs in its commands."""
        return '%08x' % zlib.crc32(struct.pack('<%dH' % (len(self.base.records[key].fields) - 1), *map(self.number, self.base.records[key].fields[1:])))

    def too_long(self, key, plan):
        """A stretch without an end must fit into what the game reads at once."""
        def longest(order):
            most = size = 0
            for place, raw in order:
                number = struct.unpack_from('<H', raw)[0]
                size += len(raw)
                most = max(most, size)
                if number == 0xFFFF or number & 0x3FFF in (GOTO, CHOICE):
                    size = 0
            return most
        new, old = longest(self.order(key, plan)), longest(self.order(key, self.original(key)))
        if new > max(old, RUN):
            return '這一段劇情太長了，遊戲一次只讀 32 KB'

    # --- writing
    def _raw(self, entry, state):
        """Bytes of a new unit."""
        kind, values = entry[0], entry[1:]
        if kind == 'say':
            return _say(values[0]) if state == OPEN else SHOW + _say(values[0]) + HIDE
        if kind == 'wait':
            return _command(67, values[0])
        if kind == 'sound':
            return _command(59, values[0])
        if kind == 'notice':
            raw = _notice(values[0])
        elif kind == 'give':
            thing, count = values
            name = self.name(thing)
            raw = _command(story.GIFT, thing, count) + _command(59, 70) + _notice('得到%s%s' % (name, '' if count == 1 else ' × %d' % count))
        elif kind == 'learn':
            raw = _command(131, *values) + _command(59, 70) + _notice('%s學會%s' % (HEROES[values[0]], self.name(values[1])))
        elif kind == 'money':
            raw = (_command(story.PURSE, 0, 0) + _command(story.GET, 0, values[0]) + _command(story.PURSE, 0, 1) + _command(59, 70)
                   + _notice('得到%d文錢' % values[0]))
        else:
            raw = struct.pack('<2H', story.START_FIGHT, values[0])
        return HIDE + raw + SHOW if state == OPEN else raw

    def name(self, thing):
        return self.base.names.get('thing:%d' % thing, '')

    def write(self, record, plan):
        """The record with its commands in the order of the plan."""
        order, fields, money = self.order(record.key, plan), [record.fields[0]], False
        for place, raw in order:
            if place is not None:
                field = record.fields[place]
            else:
                number = struct.unpack_from('<H', raw)[0] & 0x3FFF
                field = Field(*story.meaning(raw, 0, number, len(raw), money))
            fields.append(field)
            if self.number(field) == story.PURSE:
                money = field.value == (0, 0)
        out = Record(record.kind, record.number, record.file, fields)
        out.before, out.order = record.fields, order
        return out

    def order(self, key, plan):
        """[(place in the record or None, bytes)] of every command of the event."""
        commands, out = self.story.events[self.base.records[key].number], []
        for state, entry, block, _ in self.layout(key, plan):
            if block:
                for place in range(block.first, block.last + 1):
                    _, _, name, at = commands[place - 1]
                    out.append((place, self.story.files[name].command(at)))
            else:
                raw = self._raw(entry, state)
                out += [(None, part) for part in story.split(raw)]
        return out
