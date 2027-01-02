"""Story files talk1-8.dat: the texts and gifts of every event, as records the rest of the tool can edit.

File = 0x200 bytes header, a table of 1001 places (event number % 1000, the last for 1000, 2000 ...), then commands without gaps.
Every place counts from 0x200. Command = word number (top two bits: marks), then values. Texts are Big5 and end with %Q.
Only changed commands are replaced. The table and all jumps then follow the commands they lead to.
"""
import bisect
import re
import struct

NAMES = ['talk%d.dat' % n for n in range(1, 9)]
START = 0x200
TABLE = 1001
EVENT, MARK = 0xE0FF, 0xE000        # low words of the made-up tags: event number, MARK + command
GIFT, START_FIGHT, PURSE = 128, 777, 779
STOP = 999                          # stands for FFFF, the end of a part
GET, PAY, SHORT = 30, 31, 33           # variable += amount, -= amount, <= amount: jump
AMOUNTS = (GET, PAY, SHORT)
MOST_MONEY = 32767                  # the game reads the amount as a signed number of 16 bits (40000 taken away gave 25536 more)
MONEY = 0xF000                      # the same three while the variable holds the money: MONEY + command
EDIT = (1, 2, 4, 6, 90)             # commands with a text to edit
MOST_LINES = 6                      # of the original speeches
LONGEST = 200                       # bytes; the longest original text is checked in the tests
CODES = re.compile(r'%(?:N|K|B|C[0-9]|S[0-9]|G[0-9])')

TEXT = {1: 14, 2: 14, 3: 14, 4: 14, 5: 14, 6: 14, 89: 10, 90: 10, 194: 2}        # command: where its text starts
LENGTH = {7: 2, 8: 4, 9: 2, 10: 6, 11: 6, 12: 8, 13: 4, 14: 4, 15: 6, 16: 8, 17: 8, 18: 4, 19: 2, 21: 8, 22: 8, 25: 4, 26: 4, 27: 14, 28: 6, 29: 6, 30: 6, 31:
    6, 32: 10, 33: 10, 34: 4, 35: 8, 36: 8, 37: 2, 38: 4, 39: 4, 40: 8, 42: 2, 43: 2, 44: 6, 45: 6, 46: 4, 47: 4, 48: 4, 49: 4, 50: 10, 51: 2, 52: 16,
    53: 2, 54: 6, 55: 4, 56: 4, 57: 4, 58: 10, 59: 4, 60: 2, 61: 2, 62: 18, 64: 2, 65: 4, 66: 16, 67: 4, 68: 4, 69: 4, 70: 10, 71: 6, 72: 4, 73: 8,
    74: 2, 75: 4, 76: 6, 77: 6, 78: 4, 79: 16, 80: 2, 81: 10, 82: 6, 83: 16, 84: 6, 85: 2, 86: 10, 88: 4, 91: 4, 92: 4, 93: 4, 94: 2, 95: 2, 97: 2,
    98: 4, 99: 4, 100: 6, 101: 4, 102: 6, 103: 6, 104: 6, 105: 2, 106: 4, 107: 6, 108: 6, 110: 6, 111: 6, 112: 2, 113: 6, 114: 8, 115: 4, 117: 6, 118:
    4, 119: 4, 120: 10, 121: 2, 122: 2, 123: 10, 124: 2, 125: 2, 126: 10, 127: 10, 128: 6, 129: 8, 130: 8, 131: 6, 132: 8, 134: 10, 135: 2, 136: 6,
    137: 2, 138: 14, 139: 4, 140: 6, 141: 6, 142: 8, 143: 2, 144: 4, 145: 6, 146: 6, 147: 2, 148: 2, 149: 2, 150: 6, 151: 10, 152: 2, 153: 10, 154: 4,
    155: 2, 156: 2, 157: 8, 158: 2, 159: 2, 160: 2, 161: 4, 162: 4, 163: 8, 164: 8, 165: 10, 166: 10, 167: 8, 168: 8, 170: 2, 171: 2, 172: 2, 173: 2,
    174: 6, 175: 2, 176: 2, 177: 2, 178: 4, 179: 10, 180: 2, 181: 8, 182: 8, 183: 8, 184: 12, 185: 12, 186: 2, 187: 2, 188: 2, 189: 2, 190: 2, 191: 4,
    192: 2, 193: 12, 195: 8, 196: 2, 197: 8, 198: 8, 199: 8, 200: 12, 201: 12, 202: 12, 204: 12, 205: 2, 206: 4, 207: 6, 208: 6, 209: 4, 210: 2, 211:
    2, 212: 2, 214: 2, 215: 4, 216: 10, 217: 6, 218: 10, 221: 8, 222: 8, 223: 8, 224: 8, 226: 8, 227: 6, 228: 8, 229: 8, 230: 16, 231: 16, 232: 8,
    233: 2, 777: 4, 778: 4, 779: 6, 780: 12, 781: 4, 782: 8, 783: 8, 784: 6, 785: 4, 786: 2, 1024: 2, 1025: 2, 1026: 2}
COUNTED = {20: (4, 6), 109: (4, 2), 116: (4, 6), 169: (4, 12)}      # start + size * the number in the first value
JUMPS = {41: 2, 87: 2, 203: 6}       # lists of jumps, end with FF00FF00
JUMP = {15: 2, 16: 4, 17: 4, 21: 4, 22: 4, 32: 6, 33: 6, 35: 4, 36: 4, 110: 2, 111: 2, 126: 6, 127: 6, 129: 4, 130: 4, 138: 10, 163: 4, 164: 4, 165: 6, 166:
    6, 167: 4, 168: 4, 184: 8, 185: 8, 200: 8, 201: 8, 202: 8, 204: 8, 207: 2, 213: 10, 220: 10, 225: 10, 230: 12, 231: 12}       # command: where its jump stands


CHEST, BOXES = 90, (4, 6)           # the text of a chest brings the size of its box; speech with a box of fixed size


class BadStory(Exception):
    """A story file is not what this tool expects."""


def _size(data, at):
    """(number, length) of the command at `at`"""
    word = lambda n: struct.unpack_from('<H', data, at + 2 * n)[0]
    if word(0) == 0xFFFF:
        return 0xFFFF, 2
    number = word(0) & 0x3FFF
    if number in TEXT or number == 105 and data[at + 6:at + 9] == b'\x33\x23%':
        end = data.find(b'%Q', at + TEXT.get(number, 8))
        if end < 0:
            raise BadStory('text without an end')
        return number, end + 2 - at
    if number in (23, 24, 63, 133):
        count, stop = {23: (1, 0xFF00), 24: (1, 0xFF00), 63: (2, 0xFF00), 133: (1, 0)}[number]
        while word(count) != stop:
            count += 1
        return number, 2 * count + (6 if number in (23, 24) else 2)
    if number in COUNTED:
        start, size = COUNTED[number]
        return number, start + size * (word(1) & 0x3FFF)
    if number in JUMPS:
        size = JUMPS[number]
        while data[at + size:at + size + 4] != b'\x00\xff\x00\xff':
            size += 4
            if at + size > len(data):
                raise BadStory('list without an end')
        return number, size + 4
    if number not in LENGTH:
        raise BadStory('unknown command %d' % number)
    return number, LENGTH[number]


def _jumps(number, at, size):
    """Places inside the command that hold a jump."""
    if number in JUMP:
        return [at + JUMP[number]]
    if number in JUMPS:
        return range(at + JUMPS[number], at + size - 4, 4)
    return [at + size - 4] if number in (23, 24) else []


def split(raw):
    """Bytes of several commands, one by one."""
    at, out = 0, []
    while at < len(raw):
        _, size = _size(raw, at)
        out.append(raw[at:at + size])
        at += size
    return out


def meaning(data, at, number, size, money):
    """(tag, value) of a command. money: does variable 0 hold the money now?"""
    tag, value = MARK + (number if number != 0xFFFF else STOP), ()
    if number in TEXT:
        value = data[at + TEXT[number]:at + size - 2].decode('cp950', 'replace')
    elif number in AMOUNTS:
        value = struct.unpack_from('<2H', data, at + 2)
        if money and value[0] == 0:
            tag = MONEY + number
    elif number == START_FIGHT:
        value = struct.unpack_from('<H', data, at + 2)
    elif number not in COUNTED and number != 0xFFFF and not len(_jumps(number, at, size)):
        value = struct.unpack_from('<%dh' % (size // 2 - 1), data, at + 2)
    return tag, value


def table_length(data):
    """The table of events ends where the first event begins: 701 numbers in talk1 and talk4, 1001 in the others.
    What follows must not be taken for the table: in talk1 it is event 100, which starts a new game."""
    length, n = TABLE, 1
    while n < length:
        place = struct.unpack_from('<I', data, START + 4 * n)[0]
        if 4 * n < place < 4 * length:
            length = place // 4
        n += 1
    return length


def stored_size(size):
    """The head of a story file is that of a DOS program and holds the size of the file: bytes in the last block of 512, number of blocks.
    True for all files of the original. The game also runs with a wrong one (seen), but the file should stay true."""
    return size % 512, -(-size // 512)


class File:
    """One talk file: data and its commands [(at, number, size)]."""

    def __init__(self, data):
        self.data = data
        try:
            table = struct.unpack_from('<%dI' % table_length(data), data, START)
            self.starts = {n: v + START for n, v in enumerate(table) if START + 4 * len(table) <= v + START < len(data)}
            self.first = at = min(self.starts.values())
            self.commands = []
            while at < len(data):
                number, size = _size(data, at)
                self.commands.append((at, number, size))
                at += size
        except (struct.error, ValueError):
            raise BadStory('a story file is cut off')
        if at != len(data):
            raise BadStory('a story file is cut off')

    def command(self, at):
        return self.data[at:at + _size(self.data, at)[1]]

    def targets(self):
        """Places a jump leads to; for one that leads into the middle of a command, the place of that command."""
        places = [at for at, _, _ in self.commands]
        found = (struct.unpack_from('<I', self.data, p)[0] + START for at, number, size in self.commands for p in _jumps(number, at, size))
        return {places[bisect.bisect_right(places, t) - 1] for t in found if self.first <= t < len(self.data)}

    def rebuild(self, changed, amounts=(), orders=()):
        """Bytes of the file with {at: new bytes of that command}, {at: new bytes right after the command number} and
        orders {at of an event's first command: (at of its last, [at of an old command, or bytes of a new one])}."""
        if not changed and not amounts and not orders:
            return self.data
        old, out, new = self.data, bytearray(self.data[:self.first]), {}
        places = [at for at, _, _ in self.commands]
        sizes, wanted, todo, until = {at: size for at, _, size in self.commands}, [], [], -1
        for at in places:
            if at in orders:
                until, items = orders[at]
                todo += items
            elif at > until:
                todo.append(at)
        for item in todo:
            if isinstance(item, bytes):
                wanted.append(_size(item, 0)[0])
                out += item
                continue
            new[item] = len(out)
            out += changed.get(item, old[item:item + sizes[item]])
            wanted.append(_size(old, item)[0])

        def move(target):
            """A few jumps of the original lead into the middle of a command or nowhere: they stay as wrong as they were."""
            if not self.first <= target + START < len(old):
                return target
            near = places[bisect.bisect_right(places, target + START) - 1]
            return new[near] + target + START - near - START
        for n in self.starts:
            struct.pack_into('<I', out, START + 4 * n, move(self.starts[n] - START))
        for at, number, size in self.commands:
            for place in _jumps(number, at, size) if at in new and at not in changed else ():
                struct.pack_into('<I', out, new[at] + place - at, move(struct.unpack_from('<I', old, place)[0]))
        for at in amounts:
            if at not in new:
                continue
            out[new[at] + 2:new[at] + 2 + len(amounts[at])] = amounts[at]
        struct.pack_into('<2H', out, 2, *stored_size(len(out)))
        if [c[1] for c in File(bytes(out)).commands] != wanted:
            raise BadStory('the changed story file reads differently')
        return bytes(out)


class Story:
    """All story files. events: {event number: [(tag, value, file name, at)]}, every command of the event in order.

    value: text, or numbers. Commands that hold jumps have no value: jumps follow by themselves.
    """

    def __init__(self, data):
        self.files = {name: File(data[name]) for name in NAMES}
        self.events = {}
        for part, name in enumerate(NAMES):
            file, first = self.files[name], {}
            for n, at in sorted(file.starts.items(), reverse=True):
                first[at] = part * 1000 + n
            places, turn, money = sorted(first), -1, False
            for at, number, size in file.commands:
                while turn + 1 < len(places) and at >= places[turn + 1]:
                    turn, money = turn + 1, False
                tag, value = meaning(file.data, at, number, size, money)
                if number == PURSE:         # (0, 0) money into variable 0, (0, 1) back
                    money = value == (0, 0)
                self.events.setdefault(first[places[max(turn, 0)]], []).append((tag, value, name, at))

    def build(self, changed, orders=()):
        """{file name: bytes}. changed: {event number: [value of every original command]}, orders: {event number: [(its place from 1 or None, bytes)]}"""
        new, amounts = {name: {} for name in NAMES}, {name: {} for name in NAMES}
        for event, values in changed.items():
            for (tag, old, name, at), value in zip(self.events[event], values):
                if value == old:
                    continue
                data = self.files[name].data
                if isinstance(old, str):
                    head = bytearray(data[at:at + TEXT[tag - MARK]])
                    if tag - MARK == CHEST:
                        struct.pack_into('<2H', head, 6, *chest_box(value))
                    elif tag - MARK in BOXES:
                        size = struct.unpack_from('<2H', head, 10)
                        if fits(old, *size) and not fits(value, *size):     # a short box with a longer text now
                            struct.pack_into('<2H', head, 10, *(max(pair) for pair in zip(size, chest_box(value))))
                    new[name][at] = bytes(head) + value.encode('cp950') + b'%Q'
                elif tag == MARK + GIFT:
                    new[name][at] = data[at:at + 2] + struct.pack('<2h', *value)
                elif tag == MARK + START_FIGHT:
                    new[name][at] = data[at:at + 2] + struct.pack('<H', *value)
                elif tag - MONEY in AMOUNTS:
                    amounts[name][at] = struct.pack('<2H', *value)
                else:
                    raise BadStory('command %X cannot be changed' % tag)
        moved = {name: {} for name in NAMES}
        for event in orders:
            commands = self.events[event]
            moved[commands[0][2]][commands[0][3]] = commands[-1][3], [raw if place is None else commands[place - 1][3] for place, raw in orders[event]]
        return {name: file.rebuild(new[name], amounts[name], moved[name]) for name, file in self.files.items()}


def plain(text):
    """A text as the player reads it, in one line."""
    return CODES.sub(lambda m: ' ' if m[0] == '%N' else '', text).strip()


def lines(text):
    """Lines the text takes in the speech box: 16 Chinese letters each, longer lines are broken by the game (seen in the DVD version)."""
    return sum(max(1, -(-len(CODES.sub('', part).encode('cp950', 'replace')) // 32)) for part in text.split('%N'))


def chest_box(text):
    """Width and height of the box of a chest text: 2 for each Chinese letter and for each line. True for all 885 of the original.
    In a box too narrow the game shows the text again and again and never gives the thing (seen in the DVD version)."""
    return min(32, max(2, *(len(CODES.sub('', part).encode('cp950', 'replace')) for part in text.split('%N')))), 2 * lines(text)


def fits(text, width, height):
    return 2 * sum(max(1, -(-len(CODES.sub('', part).encode('cp950', 'replace')) // max(width, 1))) for part in text.split('%N')) <= height


def editable(tag):
    """Is there something to change in a command with this tag?"""
    return tag >= MONEY or tag - MARK in EDIT or tag - MARK in (GIFT, START_FIGHT)
