"""What uses what: links between records."""
from . import names, places


def person(number):
    """Key of the person behind a number in a script. 0, 1, 2 are places of the party. Several monsters of one kind in
    a fight are copies with numbers of the same ten: 194 to 198 are all monster 194."""
    if 10 <= number < 2000:
        return 'person:%d' % (number // 10 * 10 + 4)
    return 'person:%d' % number if 2000 <= number < 2010 else None


def outgoing(record):
    """[(place of the field, key of the other record, what for)]"""
    out = []
    for place, field in enumerate(record.fields):
        if isinstance(field.value, str):
            continue
        low, values = field.tag & 0xFFFF, field.value
        for value, label, kind, _, _ in names.describe(record, place):
            if value is None or values[value] in names.NONE:
                continue
            if kind == 'event':
                if values[value]:
                    out.append((place, 'event:%d' % values[value], label))
            elif kind in ('script', 'fight', 'shop', 'run'):
                out.append((place, 'script:%d' % values[value], label))
            elif kind in ('thing', 'spell') and values[value] > 0:
                out.append((place, 'thing:%d' % values[value], label))
        if record.kind == 'role' and low == places.ROLE:
            out.append((place, 'scene:%d' % values[0], '站在這張地圖'))
        if record.file < 0:
            continue
        if low == 0x2005 and len(values) >= 2 and person(values[0]):
            out.append((place, person(values[0]), '戰鬥裡的怪物'))
        elif low == 0x2042 and len(values) == 1:
            out.append((place, 'thing:%d' % values[0], '商店賣'))
        elif low == 0x2022 and len(values) >= 2 and person(values[1]):
            out.append((place, person(values[1]), '檢查是不是這個人'))
    return out


def incoming(records):
    """{key: [(key of the user, what for)]}"""
    back = {}
    for key, record in records.items():
        for _, other, label in outgoing(record):
            entry = (key, label)
            users = back.setdefault(other, [])
            if entry not in users:
                users.append(entry)
    return back
