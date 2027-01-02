"""Record files of New PAL: GFight1-4, ghero, gmon, glevel, gitem, gmagic, gmap (.dat) and their index GeIndex.dat.

A file = 0x200 bytes header, then records without gaps. Record = fields up to the tag 7F00FFFF. Field = tag, then values:
7F n0 kkkk: n numbers; 7FF0 kkkk: numbers up to the next tag; 7FF2 kkkk: Big5 text, ends with %% or %Q.
"""
import os
import struct

from . import places, story

FILES = ['GFight1', 'GFight2', 'GFight3', 'GFight4', 'ghero', 'gmon', 'glevel', 'gitem', 'gmagic', 'gmap']
INDEX = 'GeIndex'
PICTURES = 'all_item.act'           # only changed for new items (copies.py)
ALL = [f + '.dat' for f in FILES + [INDEX]] + story.NAMES + [places.NAME, PICTURES]
END = 0x7F00FFFF
START = 0x200
KINDS = {0x0000: 'thing', 0x1000: 'person', 0x2000: 'script', 0x3000: 'map'}


class BadFile(Exception):
    """The file is not what this tool expects."""


class Field:
    """One field: tag, value (tuple of numbers, or text) and, for text, its original bytes and end mark."""
    __slots__ = ('tag', 'value', 'raw', 'end')

    def __init__(self, tag, value, raw=None, end=None):
        self.tag, self.value, self.raw, self.end = tag, value, raw, end

    def copy(self):
        return Field(self.tag, self.value, self.raw, self.end)

    def pack(self):
        head = struct.pack('<I', self.tag)
        if not isinstance(self.value, str):
            return head + struct.pack('<%di' % len(self.value), *self.value)
        # text nobody edited keeps its bytes: some texts are not clean Big5
        raw = self.raw if self.raw is not None and decode(self.raw) == self.value else self.value.encode('cp950')
        end = self.end if raw is self.raw and self.end is not None else self.end or b'%%'
        return head + raw + end


def decode(raw):
    return raw.decode('cp950', 'replace')


class Record:
    """kind ('thing', 'person', 'script', 'map'), number, file number, fields."""
    __slots__ = ('kind', 'number', 'file', 'fields', 'before', 'order')

    def __init__(self, kind, number, file, fields):
        self.kind, self.number, self.file, self.fields = kind, number, file, fields
        self.before = self.order = None      # an event with another order: its fields in the old order, and the new order (steps.py)

    @property
    def key(self):
        return '%s:%d' % (self.kind, self.number)

    def copy(self):
        return Record(self.kind, self.number, self.file, [f.copy() for f in self.fields])

    def pack(self):
        return b''.join(f.pack() for f in self.fields) + struct.pack('<I', END)


def _u32(data, place):
    if place + 4 > len(data):
        raise BadFile('file ends too early')
    return struct.unpack_from('<I', data, place)[0]


def _field(data, place, tags):
    tag = _u32(data, place)
    if tag not in tags:
        raise BadFile('unknown tag %08X at %X' % (tag, place))
    start, count = place + 4, (tag >> 20) & 15
    if count < 15:
        if start + 4 * count > len(data):
            raise BadFile('file ends too early')
        return Field(tag, struct.unpack_from('<%di' % count, data, start)), start + 4 * count
    if (tag >> 16) & 15 == 2:
        end = start
        while not (data[end:end + 2] in (b'%%', b'%Q') and end + 6 <= len(data) and _u32(data, end + 2) in tags):
            end += 2 if end < len(data) and data[end] >= 0x80 else 1
            if end >= len(data):
                return _open_text(data, tag, start, tags)
        raw = data[start:end]
        return Field(tag, decode(raw), raw, data[end:end + 2]), end + 2
    end = start
    while _u32(data, end) not in tags:
        end += 4
    return Field(tag, struct.unpack_from('<%di' % ((end - start) // 4), data, start)), end


def _open_text(data, tag, start, tags):
    """A text whose end mark was overwritten (an old randomizer does that): it ends where the rest of the record reads well."""
    for end in range(start, len(data) - 3):
        if _u32(data, end) not in tags:
            continue
        place = end
        try:
            while place < len(data):
                field, place = _field(data, place, tags)
                if field.tag == END:
                    break
        except BadFile:
            continue
        if field.tag == END and place == len(data):
            raw = data[start:end]
            return Field(tag, decode(raw), raw, b''), end
    raise BadFile('text without an end at %X' % start)


class Database:
    """All records of one set of files. records: {key: Record}, in file order."""

    def __init__(self, data):
        """data: {file name with .dat: bytes}"""
        self.data = data
        self.index = data[INDEX + '.dat']
        self.headers, self.records, self.tags = {}, {}, self._tags()
        starts = self._starts()
        for number, name in enumerate(FILES):
            self._read(number, data[name + '.dat'], starts[number])
        # the index must lead to our records exactly; this also finds a damaged or foreign index
        if self._build_records({})[INDEX + '.dat'] != self.index:
            raise BadFile('GeIndex.dat does not fit the other files')
        try:
            self.story = story.Story(data)
        except story.BadStory as error:
            raise BadFile(str(error))
        for number, commands in self.story.events.items():
            fields = [Field(story.EVENT, (number,))] + [Field(tag, value) for tag, value, _, _ in commands]
            record = Record('event', number, -1, fields)
            self.records[record.key] = record
        try:
            self.places = places.Places(data[places.NAME])
        except places.BadPlaces as error:
            raise BadFile(str(error))
        for kind, tag, table in (('role', places.ROLE, self.places.people), ('scene', places.SCENE, self.places.scenes)):
            for number, (_, words) in table.items():
                record = Record(kind, number, -2, [Field(tag + 0xFF, (number,))] + [Field(tag + n, (w,)) for n, w in enumerate(words)])
                self.records[record.key] = record
        # people the story moves or poses: their look cannot be changed safely
        self.actors = {f.value[0] for r in self.records.values() if r.kind == 'event' for f in r.fields if f.tag - story.MARK == 10 and f.value}
        self.names = {k: next((f.value for f in r.fields if isinstance(f.value, str) and f.tag & 0xFFFF == 0xF000), '')
                      for k, r in self.records.items()}

    @classmethod
    def load(cls, folder):
        data = {}
        for name in ALL:
            with open(os.path.join(folder, name), 'rb') as f:
                data[name] = f.read()
        return cls(data)

    def _numbers(self):
        if len(self.index) % 4 or len(self.index) < 8:
            raise BadFile('GeIndex.dat has a strange length')
        return struct.unpack('<%dI' % (len(self.index) // 4), self.index)

    def _tags(self):
        numbers = self._numbers()
        count = numbers[0]
        if not 0 < count < 1000 or len(numbers) < 2 + 2 * count:
            raise BadFile('GeIndex.dat is not the index of New PAL')
        return set(numbers[2:2 + 2 * count:2])

    def _entries(self):
        """Places in the index where the entries start: tag, number, place, file follow."""
        numbers = self._numbers()
        place = 1 + 2 * numbers[0]
        try:
            groups = numbers[place]
            place += 1
            for _ in range(groups):
                count = numbers[place]
                place += 1
                for _ in range(count):
                    numbers[place + 4]
                    yield place + 1
                    place += 5
        except IndexError:
            raise BadFile('GeIndex.dat is cut off')
        if place != len(numbers):
            raise BadFile('GeIndex.dat has something after its end')

    def _starts(self):
        numbers, starts = self._numbers(), {n: [] for n in range(len(FILES))}
        for entry in self._entries():
            _, _, place, file = numbers[entry:entry + 4]
            if file not in starts:
                raise BadFile('GeIndex.dat names an unknown file')
            starts[file].append(place + START)
        return {n: sorted(places) for n, places in starts.items()}

    def _read(self, number, data, starts):
        """The game finds every record through the index, so we do too."""
        if len(data) < START or not starts or starts[0] != START or starts[-1] >= len(data):
            raise BadFile('%s.dat does not fit GeIndex.dat' % FILES[number])
        self.headers[number] = data[:START]
        for start, stop in zip(starts, starts[1:] + [len(data)]):
            part, place, fields = data[start:stop], 0, []
            while True:
                field, place = _field(part, place, self.tags)
                if field.tag == END:
                    break
                fields.append(field)
            if place != len(part):
                raise BadFile('something after a record in ' + FILES[number])
            if not fields or not isinstance(fields[0].value, tuple) or len(fields[0].value) != 1:
                raise BadFile('record without a number in ' + FILES[number])
            kind = KINDS.get(fields[0].tag & 0xFFFF)
            if kind is None:
                raise BadFile('record of an unknown kind in ' + FILES[number])
            record = Record(kind, fields[0].value[0], number, fields)
            if record.key in self.records:
                raise BadFile('record %s is there twice' % record.key)
            self.records[record.key] = record

    def build(self, replaced=None):
        """Bytes of every file, with the records of `replaced` {key: Record} in place of ours."""
        replaced = replaced or {}
        try:
            events = [r for r in replaced.values() if r.kind == 'event']
            talks = self.story.build({r.number: [f.value for f in (r.before or r.fields)[1:]] for r in events}, {r.number: r.order for r in events if r.order})
        except story.BadStory as error:
            raise BadFile(str(error))
        for record in replaced.values():
            if record.kind == 'role' and tuple(f.value[0] for f in record.fields[1:])[places.LOOK:places.FACE + 1] not in self.places.poses:
                raise BadFile('人物 %d 的外形、動作和面向合不起來' % record.number)
        words = lambda kind: {r.number: [f.value[0] for f in r.fields[1:]] for r in replaced.values() if r.kind == kind}
        return {**self._build_records(replaced), **talks, PICTURES: self.data[PICTURES], places.NAME: self.places.build(words('role'), words('scene'))}

    def _build_records(self, replaced):
        parts = {n: [self.headers[n]] for n in range(len(FILES))}
        size = {n: 0 for n in parts}
        places = {}
        for key, old in self.records.items():
            if old.file < 0:        # story and maps are built elsewhere
                continue
            record = replaced.get(key, old)
            data = record.pack()
            places[(record.file, record.fields[0].tag, record.number)] = size[record.file]
            parts[record.file].append(data)
            size[record.file] += len(data)
        out = {FILES[n] + '.dat': b''.join(p) for n, p in parts.items()}
        out[INDEX + '.dat'] = self._build_index(places)
        return out

    def _build_index(self, places):
        numbers = list(self._numbers())
        for entry in self._entries():
            tag, number, _, file = numbers[entry:entry + 4]
            if (file, tag, number) not in places:
                raise BadFile('GeIndex.dat does not fit the other files')
            numbers[entry + 2] = places[(file, tag, number)]
        return struct.pack('<%dI' % len(numbers), *numbers)
