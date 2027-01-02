"""The list of edits, the mod file, and the changed files made from them.

A change is {(record key, field place, value number or None for text): new value}. Places never move, because records
and fields are not added or removed.
"""
import json

from . import names
from .files import BadFile, Database

FORMAT = 'newpal-mod'
VERSION = 1
LOW, HIGH = -(1 << 31), (1 << 31) - 1


class BadChange(Exception):
    """An edit that must not be made. The text is meant for the user."""


class Changes:
    def __init__(self, database):
        self.base = database
        self.edits = {}
        self.about = {'name': '', 'author': '', 'note': ''}

    # --- reading
    def record(self, key):
        """The record with the edits in it."""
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
        return record

    def records(self):
        changed = {key for key, _, _ in self.edits}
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

    def set(self, key, place, value, new, pair=True):
        """Make one edit. The original value takes the edit away. With `pair`, max HP also sets HP (and MP)."""
        self.check(key, place, value, new)
        if new == self.original(key, place, value):
            self.edits.pop((key, place, value), None)
        else:
            self.edits[(key, place, value)] = new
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
        self.edits.pop((key, place, value), None)

    def clear(self):
        self.edits.clear()

    def listing(self):
        """Every edit in words, in file order."""
        order = {k: n for n, k in enumerate(self.base.records)}
        out = []
        for (key, place, value), new in sorted(self.edits.items(), key=lambda e: (order[e[0][0]], e[0][1], e[0][2] or 0)):
            _, (_, label, kind, _, flip) = self._meaning(key, place, value)
            old = self.original(key, place, value)
            out.append({'key': key, 'place': place, 'value': value, 'name': self.name(key), 'label': label,
                        'old': -old if flip else old, 'new': -new if flip else new, 'type': kind})
        return out

    # --- mod file
    def to_json(self):
        rows = [{'record': key, 'field': place, 'value': value, 'what': '%s：%s' % (self.name(key), self._meaning(key, place, value)[1][1]),
                 'old': self.original(key, place, value), 'new': new}
                for key, place, value, new in ((r['key'], r['place'], r['value'], self.edits[(r['key'], r['place'], r['value'])]) for r in self.listing())]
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
        for row in data['changes']:
            what = row.get('what', '?') if isinstance(row, dict) else '?'
            try:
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
        wanted = {key: self.record(key) for key in {k for k, _, _ in self.edits}}
        out = self.base.build(wanted)
        again = Database(out)
        if list(again.records) != list(self.base.records):
            raise BadFile('the new files do not hold the same records')
        for key, record in again.records.items():
            expected = wanted.get(key, self.base.records[key])
            if [(f.tag, f.value) for f in record.fields] != [(f.tag, f.value) for f in expected.fields]:
                raise BadFile('record %s came out wrong' % key)
        return out
