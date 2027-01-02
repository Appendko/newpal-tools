"""maps.dat: the people and things that stand on the maps, and the settings of every map. All records have a fixed size,
so an edit changes only its own two bytes."""
import struct

from .story import EDIT, MARK, START_FIGHT, plain

NAME = 'maps.dat'
START = 0x200
ROLE, SCENE = 0xD000, 0xD100        # low words of the made-up tags: + number of the word
ROLE_WORDS, SCENE_WORDS = 13, 7
MAP, NUMBER, LOOK, MOVE, FACE, X, Y, EVENT, PATH, STEP, FLAGS = range(11)
EFFECTS = 2
FAR = (156, 139)                    # the largest x and y of the original
NOBODY = 0xFFFF


class BadPlaces(Exception):
    """maps.dat is not what this tool expects."""


def _table(data, place, stop, words):
    """[(place in the file, numbers)] up to the word FFFF"""
    out = []
    while place + 2 <= stop and struct.unpack_from('<H', data, place)[0] != NOBODY:
        if place + 2 * words > stop:
            raise BadPlaces('a table of maps.dat is cut off')
        out.append((place, struct.unpack_from('<%dH' % words, data, place)))
        place += 2 * words
    return out


class Places:
    """people: {number: (place in the file, 13 numbers)}, scenes: {map: (place, 7 numbers)}, names: {map: name}"""

    def __init__(self, data):
        self.data = data
        try:
            parts = [n + START for n in struct.unpack_from('<25i', data, START)]
        except struct.error:
            raise BadPlaces('maps.dat is cut off')
        if any(not START < p <= len(data) for p in parts[1:5] + parts[20:22]):
            raise BadPlaces('maps.dat has a strange table of parts')
        people = _table(data, parts[1], parts[2], ROLE_WORDS)
        self.people = {w[NUMBER]: (at, w) for at, w in people}
        if len(self.people) != len(people):
            raise BadPlaces('a person is there twice')
        self.scenes = {w[0]: (at, w) for at, w in _table(data, parts[3], parts[4], SCENE_WORDS)}
        self.names, place = {}, parts[20]
        while place < parts[21]:
            number = struct.unpack_from('<H', data, place)[0]
            end = data.find(b'%Q', place + 2)
            if number == NOBODY or not 0 <= end < parts[21]:
                break
            self.names[number] = data[place + 2:end].decode('cp950', 'replace')
            place = end + 2
        self.looks = {w[LOOK] for _, w in people}
        # look, movement and direction must fit: without a picture for them the game stops with "Act Err(Misc:newRoleInit)"
        self.poses = {w[LOOK:FACE + 1] for _, w in people}
        self.paths = {w[PATH] for _, w in people} | {0}

    def pose(self, look, move, face):
        """(look, movement, direction) the original has for this look, as near as possible to the wanted one"""
        return min((p for p in self.poses if p[0] == look), key=lambda p: (p[1] != move, p[2] != face, p[1:]))

    def build(self, people, scenes):
        """Bytes of the file. people, scenes: {number: numbers}"""
        for number, words in people.items():
            if tuple(words[LOOK:FACE + 1]) not in self.poses:
                raise BadPlaces('no picture for person %d' % number)
        out = bytearray(self.data)
        for table, changed in ((self.people, people), (self.scenes, scenes)):
            for number, words in changed.items():
                struct.pack_into('<%dH' % len(words), out, table[number][0], *words)
        return bytes(out)


def speaker(event):
    """Who speaks first in an event: the name before the first colon, or ''. event: a record of the story."""
    for field in event.fields[1:] if event else ():
        if field.tag - MARK in EDIT and isinstance(field.value, str):
            name, colon, _ = plain(field.value).partition('：')
            return name if colon and len(name) <= 8 else ''
    return ''


def fight(event):
    return next((f.value[0] for f in event.fields[1:] if f.tag == MARK + START_FIGHT), None) if event else None
