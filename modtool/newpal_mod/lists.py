"""Lists inside a battle script that can grow and shrink: what a shop sells, which monsters a fight has.

Shop: one field 2042 for every thing. Fight: field 2005 (monster number, place) for every monster, then the fields that
belong to this kind of monster (picture offsets and the like). The monster number is the kind (196 // 10) * 10 + place,
and every kind has the same extra fields in all fights of the game.
"""
from .files import Field

SHOP, MONSTER = 0x2042, 0x2005
EXTRA = (0x2048, 0x203E, 0x203A)                 # fields that go with a monster; its number is the second value
JUMPS = (0x2019, 0x201C, 0x201F, 0x2022, 0x2026, 0x203C, 0x2040, 0x2052, 0x2055)   # these count fields: nothing may move
PLACES = (4, 5, 6, 7, 8)
SHOP_MOST = 19                                   # the longest list in the original files


def low(field):
    return field.tag & 0xFFFF


def _is_monster(field):
    return low(field) == MONSTER and len(field.value) == 2 and field.value[0] > 2


def key(number):
    return 'person:%d' % (number // 10 * 10 + 4)


def _monster_fields(record):
    """Places of the fields that belong to the monsters, or None when this is not a plain list."""
    fields = record.fields
    first = [n for n, f in enumerate(fields) if _is_monster(f)]
    if not first or any(low(f) in JUMPS for f in fields):
        return None
    numbers = [fields[n].value[0] for n in first]
    if len(set(numbers)) != len(numbers) or any(fields[n].value[0] % 10 != fields[n].value[1] for n in first):
        return None
    mine = list(first)
    for n, field in enumerate(fields):
        if n in first or isinstance(field.value, str):
            continue
        if low(field) in EXTRA and len(field.value) > 2 and field.value[1] in numbers:
            mine.append(n)
    mine.sort()
    return mine if mine[0] == first[0] and mine[-1] - mine[0] + 1 == len(mine) else None


class Lists:
    """Reads and writes the lists of one Database."""

    def __init__(self, database):
        self.base = database
        self.extras = {}                         # kind of monster: [(tag, values without the number)]
        self.tags = {SHOP: None, MONSTER: None}
        for record in database.records.values():
            if record.kind != 'script':
                continue
            for field in record.fields:
                if low(field) == SHOP or _is_monster(field):
                    self.tags[low(field)] = field.tag
            if _monster_fields(record) and self.read(record, check=False):
                for number, extra in self._blocks(record):
                    self.extras.setdefault(number // 10, extra)

    def _blocks(self, record):
        out = []
        for n in _monster_fields(record):
            field = record.fields[n]
            if _is_monster(field):
                out.append((field.value[0], []))
            else:
                out[-1][1].append((field.tag, field.value[0], field.value[2:]))
        return out

    def kind(self, record):
        """'shop', 'fight' or None. Only lists that come out the same when written back may be edited."""
        if record.kind != 'script':
            return None
        shop = [n for n, f in enumerate(record.fields) if low(f) == SHOP]
        if shop:
            return 'shop' if shop[-1] - shop[0] + 1 == len(shop) and not any(low(f) in JUMPS for f in record.fields) else None
        if _monster_fields(record) is None:
            return None
        again = self.write(record, self.read(record))
        return 'fight' if [(f.tag, f.value) for f in again.fields] == [(f.tag, f.value) for f in record.fields] else None

    def read(self, record, check=True):
        """Shop: [thing number]. Fight: [[record number of the monster, place]]."""
        shop = [f.value[0] for f in record.fields if low(f) == SHOP]
        if shop:
            return shop
        return [[f.value[0] // 10 * 10 + 4, f.value[1]] for f in record.fields if _is_monster(f)]

    def write(self, record, entries):
        """A copy of the record with this list in the place of the old one."""
        out = record.copy()
        if any(low(f) == SHOP for f in record.fields):
            old = [n for n, f in enumerate(record.fields) if low(f) == SHOP]
            new = [Field(self.tags[SHOP], (thing,)) for thing in entries]
        else:
            old, new = _monster_fields(record), []
            for monster, place in entries:
                number = monster // 10 * 10 + place
                new.append(Field(self.tags[MONSTER], (number, place)))
                new += [Field(tag, (first, number) + rest) for tag, first, rest in self.extras.get(monster // 10, [])]
        out.fields[old[0]:old[-1] + 1] = new
        return out

    def spots(self, record):
        """{place: [x, y]} on the fight screen"""
        return {f.value[0]: list(f.value[1:3]) for f in record.fields if low(f) == 0x2014 and len(f.value) == 3}
