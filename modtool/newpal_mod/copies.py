"""New items and spells. Each is a copy of an old one under an unused number: its record, its line in the index and, for items, its picture.

The program itself decides by number what an item is, so a new one needs a number from the right range (DVD version, 0x4ACBF1 and others).
"""
import struct

from . import files

SPELL_FILE = 8
WEAPONS = (3301, 3467)
WORN = [(3251, 3262, '帽子'), (3201, 3210, '披風'), (3151, 3167, '衣服'), (3051, 3075, '飾品'), (3101, 3113, '鞋子')]      # full: no number is left
WHO, LEADER, OTHERS = 8, 0x80, 0x78    # field "who can use it". In a fight anyone with a new weapon is drawn as 李逍遙 (0x4AC17D), so only he may have it
MAP_USE = 3904                          # items with a script for the map work up to this number
EMPTY = (0, 61439, 65535)
SLOT, FIRST, NUMBER = 44, 3000, 0x0C    # all_item.act: one slot for every number from 3000; the number stands at the end of the slot
LAST = 4399
MOST = 100
# only the old number has what the program adds for it
OWN = {3010: '釣魚', 3901: '引路', 3904: '驅魔', 3907: '回到地面', 6152: '用錢攻擊', 6153: '用錢攻擊', 6202: '逃跑', 6253: '要有酒，而且只能用 9 次', 6301: '要有蠱', 6302: '要有蠱',
       6305: '要有蠱', 6355: '要拿鞭子', 6406: '特別的動作', 6951: '使用條件'}


class NoCopy(Exception):
    """This thing cannot be copied. The text is meant for the user."""


def _slot(number):
    return NUMBER + SLOT * (number - FIRST) - SLOT + 4


def is_who(field):
    return field.tag & 0xFFFF == 1 and field.value[0] == WHO


def _who(record):
    return next(f for f in record.fields if is_who(f))


def is_weapon(number):
    return WEAPONS[0] <= number <= WEAPONS[1]


def has_picture(data, number):
    return FIRST < number <= LAST and struct.unpack_from('<I', data[files.PICTURES], _slot(number) + SLOT - 4)[0] == number


def choices(database, number):
    """The unused numbers a copy of this thing may have, best first."""
    record, used = database.records['thing:%d' % number], {r.number for r in database.records.values() if r.kind == 'thing'}
    block = range(number, (number - 1) // 50 * 50 + 51)
    if record.file == SPELL_FILE:
        places = list(block)
    else:
        for first, last, name in WORN:
            if first <= number <= last:
                raise NoCopy('%s不能新增：遊戲只認原版的編號 %d–%d，已經沒有空的。新的會穿不上' % (name, first, last))
        weapons = range(WEAPONS[0], WEAPONS[1] + 1)
        if number in weapons:
            if not _who(record).value[1] & LEADER:
                raise NoCopy('只有李逍遙能拿的武器可以新增。別人拿新武器，戰鬥中會變成李逍遙的樣子')
            places = [n for n in block if n in weapons] + list(weapons)
        else:
            on_map = any(f.tag & 0xFFFF == 1 and f.value[0] == 1 and f.value[1] not in EMPTY for f in record.fields)
            bad = lambda n: n in weapons or any(a <= n <= b for a, b, _ in WORN) or on_map and n > MAP_USE
            places = [n for n in list(block) + list(range(3806, 3851)) + list(range(3628, 3651)) if not bad(n)]
    data = database.data[files.PICTURES]
    return [n for n in dict.fromkeys(places) if n not in used and (record.file == SPELL_FILE or not any(data[_slot(n):_slot(n) + SLOT]))]


def free(database, number):
    """An unused number for a copy of this thing."""
    found = choices(database, number)
    if not found:
        raise NoCopy('這一類已經沒有空的編號')
    return found[0]


def add(data, wanted):
    """New files. data: {file name: bytes}, wanted: {new number: (old number, number of the item whose picture it gets)}"""
    base, out, packed = files.Database(data), dict(data), {}
    pictures = bytearray(data[files.PICTURES])
    lines = {}
    for new, (old, picture) in wanted.items():
        record = base.records['thing:%d' % old].copy()
        name = files.FILES[record.file] + '.dat'
        record.fields[0].value = (new,)
        if is_weapon(new):
            who = _who(record)
            who.value = (WHO, who.value[1] & ~OTHERS)
        place = len(out[name]) + len(packed.setdefault(name, bytearray())) - files.START
        packed[name] += record.pack()
        lines.setdefault((record.file, record.fields[0].tag), []).append((old, new, place))
        if record.file != SPELL_FILE:
            pictures[_slot(new):_slot(new) + SLOT] = pictures[_slot(picture):_slot(picture) + SLOT - 4] + struct.pack('<I', new)
    for name, raw in packed.items():
        out[name] += bytes(raw)
    numbers, at = list(base._numbers()), 1
    at += 2 * numbers[0]
    result, groups = numbers[:at + 1], numbers[at]
    at += 1
    for _ in range(groups):
        count, entries = numbers[at], numbers[at + 1:at + 1 + 5 * numbers[at]]
        at += 1 + 5 * count
        for n in range(0, 5 * count, 5):
            group, tag, number, _, file = entries[n:n + 5]
            for old, new, place in lines.get((file, tag), ()):
                if number == old:
                    entries += [group, tag, new, place, file]
        result += [len(entries) // 5] + entries
    out[files.INDEX + '.dat'] = struct.pack('<%dI' % len(result), *result)
    out[files.PICTURES] = bytes(pictures)
    return out
