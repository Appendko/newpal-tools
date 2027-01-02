"""The local web page. Answers only on this PC, and only to the page it opened itself."""
import json
import os
import secrets
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import copies, install, links, lists, names, places, randomize, steps, story
from .changes import BadChange, Changes
from .files import BadFile, Database

try:
    from . import formulas
except ImportError:
    formulas = None

PAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'page', 'index.html')
GROUPS = [('spell', '法術'), ('item', '道具'), ('monster', '怪物'), ('hero', '主角'), ('level', '升級'), ('shop', '商店'), ('fight', '戰鬥'), ('event', '劇情'), ('gift', '寶物'), ('role', '人物'), ('scene', '地圖'), ('script', '腳本')]
DIALOG = ("import tkinter,tkinter.filedialog as f,sys;r=tkinter.Tk();r.withdraw();r.attributes('-topmost',1);"
          "sys.stdout.buffer.write((f.askdirectory(title=sys.argv[1]) or '').encode('utf-8'))")


class App:
    """What the page can ask for. Every public method is one request: arguments and answers are plain JSON."""

    def __init__(self):
        self.folder = self.changes = self.original_files = self._incoming = None
        self.dirty = False

    def _need(self):
        if self.changes is None:
            raise BadChange('請先打開遊戲資料夾')
        return self.changes

    # --- opening
    def start(self):
        return {'groups': GROUPS, 'random': list(randomize.GROUPS.items()), 'formulas': formulas is not None, 'damage': names.DAMAGE,
                'open': self._status() if self.changes else None}

    def choose(self, title='選擇資料夾'):
        done = subprocess.run([sys.executable, '-c', DIALOG, title], capture_output=True)
        return {'folder': done.stdout.decode('utf-8')}

    def open(self, folder):
        place = install.Folder(folder)
        originals = place.originals()
        database = Database(originals)
        changes, problems, state = Changes(database), [], place.state()
        if state and state.get('mod'):
            problems = changes.load_json(state['mod'])
        self.folder, self.changes, self.original_files = place, changes, originals
        self._incoming, self.dirty = None, False
        return {**self._status(), 'problems': problems}

    def _status(self):
        return {'folder': self.folder.path, 'installed': self.folder.state() is not None, 'foreign': self.folder.foreign(),
                'about': self.changes.about, 'count': self.changes.count(), 'dirty': self.dirty}

    def status(self):
        self._need()
        return self._status()

    # --- looking
    def list(self, group, text=''):
        changes, text = self._need(), text.strip().lower()
        edited = changes.edited()
        rows = []
        for key, record in changes.base.records.items():
            if group == 'gift' and record.kind == 'event':
                self._gift_row(rows, key, record, key in edited, text)
            elif group == 'event' and record.kind == 'event' and text != str(record.number) and not any(story.editable(f.tag) for f in record.fields):
                continue
            elif (changes.list_kinds.get(key) if group in ('shop', 'fight') else names.group(record)) == group:
                name = self._name(key)
                if text in name.lower() or text == str(record.number) or record.kind == 'event' and self._says(key, text):
                    rows.append({'key': key, 'number': record.number, 'name': name, 'edited': key in edited})
        return {'rows': rows[:1000], 'all': len(rows)}

    def _says(self, key, text):
        fields = self.changes.record(key).fields if key in self.changes.edited() else self.changes.base.records[key].fields
        return any(isinstance(f.value, str) and text in story.plain(f.value).lower() for f in fields)

    def _given(self, thing, count):
        return '%s%s' % (self.changes.name('thing:%d' % thing), '' if count == 1 else ' × %d' % count)

    def _gift_row(self, rows, key, record, edited, text):
        """An event that gives something, named after what it gives."""
        fields = self.changes.record(key).fields if edited else record.fields
        given = []
        for f in fields[1:]:
            if f.tag == story.MARK + story.GIFT:
                given.append(self._given(*f.value))
            elif f.tag in (story.MONEY + story.GET, story.MONEY + story.PAY):
                given.append('%s %d 錢' % ('得到' if f.tag == story.MONEY + story.GET else '付', f.value[1]))
            elif f.tag == story.MARK + story.START_FIGHT and 'script:%d' % f.value[0] in self.changes.base.records:
                given += [self._given(*g.value) for g in self.changes.record('script:%d' % f.value[0]).fields if g.tag & 0xFFFF == 0x2041 and g.value[0] >= 800 and abs(g.value[1]) < 1000]
        name = '事件 %d：%s' % (record.number, '、'.join(given[:4]) + ('…' if len(given) > 4 else ''))
        if given and (text in name.lower() or text in '、'.join(given).lower()):
            rows.append({'key': key, 'number': record.number, 'name': name, 'edited': edited})

    def record(self, key):
        changes = self._need()
        record = changes.record(key, grown=False)
        fields = []
        for place, field in enumerate(record.fields):
            for value, label, kind, sure, flip in names.describe(record, place):
                note = self._role_note(record, place) or names.warning(record, place, value)
                now = None if value is None and kind is None else field.value if value is None else field.value[value]
                old = None if now is None else changes.original(key, place, value)
                raw = '' if isinstance(field.value, str) else ' '.join(map(str, field.value))
                fields.append({'place': place, 'value': value, 'label': label, 'type': kind, 'sure': sure, 'raw': raw if now is None else '',
                               'now': -now if flip and now is not None else now, 'old': -old if flip and old is not None else old,
                               'link': self._link(kind, now), 'note': note and note[0], 'bad': bool(note and note[1])})
        users = [{'key': k, 'name': self._name(k), 'why': why} for k, why in self._users(key)]
        places = {}
        for place, other, why in links.outgoing(changes.record(key)):
            if other in changes.base.records:
                places.setdefault(other, {'key': other, 'name': self._name(other), 'why': why})
        return {'key': key, 'number': record.number, 'group': changes.list_kinds.get(key) or names.group(record), 'name': self._name(key), 'list': self._list(key), 'steps': self._steps(key), 'copy': self._copy(record), 'bits': names.bits(record), 'fields': fields,
                'users': users, 'uses': list(places.values()), 'hits': self._hits(record)}

    def _role_note(self, record, place):
        if record.kind != 'role':
            return None
        words, word, base = [f.value[0] for f in record.fields[1:]], place - 1, self.changes.base
        if word == places.LOOK:
            like = [self._name('role:%d' % n) for n, (_, w) in base.places.people.items() if w[places.LOOK] == words[word] and n != record.number][:3]
            text = '和%s一樣' % '、'.join(like) if like else ''
            if record.number in base.actors:
                return '劇情會控制這個人的動作，換外形可能會跳出錯誤視窗。' + text, False
            return (text, False) if text else None
        if word in (places.X, places.Y) and words[places.PATH]:
            return '這個人會照路線走，改位置可能沒有用', False
        return None

    def _copy(self, record):
        """May this thing be copied? Is it new, and whose picture has it?"""
        if record.kind != 'thing':
            return None
        changes, spell = self.changes, names.group(record) == 'spell'
        old, picture = changes.copies.get(record.number, (record.number, None))
        try:
            copies.free(changes.base, old)
            why = ''
        except copies.NoCopy as error:
            why = str(error)
        notes = ['「%s」這個效果寫在程式裡，只認原本的編號，新的不會有' % copies.OWN[old]] if old in copies.OWN else []
        if copies.is_quick(old):
            notes.append('在戰鬥中，原本的會搶在所有人前面行動；新的照身法排順序')
        if not spell:
            notes.append('新的不能放進煉蠱皿')
        if 3301 <= old <= 3467:
            notes.append('新武器只有李逍遙能拿，戰鬥中看起來都是劍' + ('，也不會打全體' if old == 3410 else ''))
        return {'why': why, 'new': record.number in changes.copies, 'from': changes.name('thing:%d' % old), 'picture': picture if not spell else None, 'notes': notes}

    def copy(self, key):
        new = self._need().copy(key)
        return {**self._edited(), 'key': new}

    def picture(self, key, number):
        self._need().set_picture(key, number)
        return self._edited()

    def _steps(self, key):
        """The event in order: one row for every unit. add: may something new come after it?"""
        changes = self.changes
        if not key.startswith('event:'):
            return None
        plan, record, rows = changes.plan(key), changes.record(key, grown=False), []
        for state, entry, block, _ in changes.steps.layout(key, plan):
            if block is None:
                rows.append({'kind': entry[0], 'new': entry, 'words': changes.step_words(entry), 'add': True})
                continue
            words = []
            for place in range(block.first, block.last + 1):
                field = record.fields[place]
                number = changes.steps.number(field)
                if isinstance(field.value, str):
                    words.append(story.plain(field.value))
                elif number == story.GIFT:
                    words.append('%s × %d' % (changes.name('thing:%d' % field.value[0]), field.value[1]))
                elif number == story.START_FIGHT:
                    words.append(self._name('script:%d' % field.value[0]))
                elif number == story.GET and block.kind:
                    words.append('%d 錢' % field.value[1])
                elif block.kind in ('wait', 'sound'):
                    words.append('%d%s' % (field.value[0], ' 毫秒' if block.kind == 'wait' else ''))
                elif number == 58 and field.value[2] == steps.GROUND:
                    words.append('打開對話框')
                elif not block.kind and block.first == block.last:
                    words.append(names.describe(record, place)[0][1] + '　' + ' '.join(map(str, field.value)))
            if not block.kind and block.first != block.last:
                words = ['選項：' + words[0]] if words else ['收起對話框']
            rows.append({'kind': block.kind, 'words': (steps.NEW[block.kind] + '：' if block.kind else '') + '　'.join(words), 'add': state is not None})
        return {'rows': rows, 'edited': key in changes.plans, 'kinds': steps.NEW, 'heroes': steps.HEROES, 'sounds': sorted(changes.steps.sounds)}

    def _plan(self, key, index):
        plan = self._need().plan(key)
        if type(index) is not int or not 0 <= index < len(plan):
            raise BadChange('沒有這個步驟')
        return plan

    def addstep(self, key, index, step):
        """A new unit after the row with this number."""
        plan = self._plan(key, index)
        plan.insert(index + 1, step)
        self.changes.set_plan(key, plan)
        return self._edited()

    def setstep(self, key, index, step):
        plan = self._plan(key, index)
        if type(plan[index]) is not list:
            raise BadChange('原版的步驟請在下面修改')
        plan[index] = step
        self.changes.set_plan(key, plan)
        return self._edited()

    def dropstep(self, key, index):
        plan = self._plan(key, index)
        del plan[index]
        self.changes.set_plan(key, plan)
        return self._edited()

    def movestep(self, key, index, up):
        """To the next place in this direction where it may stand."""
        plan, rule = self._plan(key, index), self.changes.steps
        entry = plan.pop(index)
        if type(entry) is int and rule.problem(key, plan):
            raise BadChange(rule.problem(key, plan))
        for place in (range(index - 1, -1, -1) if up else range(index + 1, len(plan) + 1)):
            new = plan[:place] + [entry] + plan[place:]
            if rule.problem(key, new) is None:
                self.changes.set_plan(key, new)
                return {**self._edited(), 'index': place}
        raise BadChange('這個方向沒有可以放的位置')

    def _list(self, key):
        changes = self.changes
        if key not in changes.list_kinds:
            return None
        spots = changes.reader.spots(changes.base.records[key])
        return {'kind': changes.list_kinds[key], 'now': changes.entries(key), 'old': changes.entries(key, original=True), 'edited': key in changes.lists,
                'most': lists.SHOP_MOST, 'places': [p for p in lists.PLACES if not spots or p in spots], 'spots': spots}

    def choices(self, kind):
        """What may go into a list: every thing or every monster."""
        changes, group = self._need(), 'item' if kind == 'shop' else 'monster'
        rows = []
        for key, record in changes.base.records.items():
            if names.group(record) == group and (group == 'monster' or changes.base.names.get(key)):
                values = {f.value[0]: f.value[1] for f in changes.record(key).fields[1:] if isinstance(f.value, tuple) and len(f.value) == 2}
                rows.append({'number': record.number, 'name': changes.name(key), 'more': '%d 錢' % values.get(9, 0) if group == 'item' else 'HP %d' % values.get(16, 0)})
        return {'rows': rows}

    def setlist(self, key, entries):
        self._need().set_list(key, entries)
        return self._edited()

    def _users(self, key):
        if self._incoming is None:
            self._incoming = links.incoming(self.changes.records())
        return self._incoming.get(key, [])

    def _name(self, key):
        """A script is named after the first thing, person or other script chain that uses it."""
        name = self.changes.name(key)
        kind = self.changes.list_kinds.get(key)
        if kind:
            entries = self.changes.entries(key)
            them = ['thing:%d' % e for e in entries] if kind == 'shop' else ['person:%d' % e[0] for e in entries]
            words = ['%s%s' % (self.changes.name(k), ' × %d' % them.count(k) if them.count(k) > 1 else '') for k in dict.fromkeys(them)]
            return '%s %s：%s' % ('商店' if kind == 'shop' else '戰鬥', key.split(':')[1], '、'.join(words[:4]) + ('…' if len(words) > 4 else ''))
        number = key.split(':')[1]
        if key.startswith('scene:'):
            return '%s（地圖 %s）' % (self.changes.base.places.names.get(int(number), '沒有名字'), number)
        if key.startswith('role:'):
            words = [f.value[0] for f in self.changes.record(key).fields[1:]]
            event = self.changes.base.records.get('event:%d' % words[places.EVENT]) and self.changes.record('event:%d' % words[places.EVENT])
            fight = places.fight(event)
            what = places.speaker(event) or (self._name('script:%d' % fight) if fight and self.changes.list_kinds.get('script:%d' % fight) == 'fight' else '') or ('沒有名字' if event else '沒有事件')
            return '%s：%s（%s）' % (self.changes.base.places.names.get(words[places.MAP], '地圖 %d' % words[places.MAP]), what, number)
        if key.startswith('event:') and '：' not in name:      # no words: named after its fight (walking monsters)
            fight = next((f.value[0] for f in self.changes.record(key).fields if f.tag == story.MARK + story.START_FIGHT), None)
            if fight is not None and self.changes.list_kinds.get('script:%d' % fight):
                name += '：' + self._name('script:%d' % fight)
        if key.startswith('script:'):
            users = list(dict.fromkeys(self.changes.name(k) for k, _ in self._users(key) if not k.startswith('script:')))
            if users:
                name += '（%s%s）' % (users[0], ' 等 %d 個' % len(users) if len(users) > 1 else '')
        return name

    def _link(self, kind, now):
        if kind == 'event':
            return {'key': 'event:%d' % now, 'name': self._name('event:%d' % now)} if 'event:%d' % now in self.changes.base.records else None
        if kind not in ('script', 'thing', 'spell', 'fight', 'shop', 'run') or now in names.NONE:
            return None
        key = ('thing:%d' if kind in ('thing', 'spell') else 'script:%d') % now
        return {'key': key, 'name': self._name(key)} if key in self.changes.base.records else None

    # --- editing
    def _edited(self):
        self._incoming, self.dirty = None, True
        return {'count': self.changes.count()}

    def set(self, key, place, value, new):
        changes = self._need()
        record, meaning = changes._meaning(key, place, value)
        if meaning[4] and isinstance(new, int):
            new = -new
        changes.set(key, place, value, new)
        return self._edited()

    def undo(self, key, place, value):
        self._need().undo(key, place, value)
        return self._edited()

    def clear(self):
        self._need().clear()
        return self._edited()

    # --- random game
    def randomize(self, seed, strength, groups):
        problems = self._need().set_random({'seed': seed, 'strength': strength, 'groups': groups})
        return {**self._edited(), 'problems': problems, 'changed': len(self.changes.told)}

    def random(self):
        """The settings now, or a fresh seed."""
        now = self._need().random
        return {'now': now, 'seed': now['seed'] if now else secrets.token_hex(4)}

    def spoilers(self):
        return {'rows': [{'group': g, 'where': w, 'old': a, 'new': b} for g, w, a, b in self._need().told]}

    def about(self, name='', author='', note=''):
        self._need().about.update(name=str(name)[:100], author=str(author)[:100], note=str(note)[:2000])
        self.dirty = True
        return {}

    def edits(self):
        return {'rows': [{**r, 'name': r['name'] if r['key'] == 'random' else self._name(r['key'])} for r in self._need().listing()], 'about': self.changes.about}

    # --- files
    def mod(self):
        return {'text': self._need().to_json(), 'name': self.changes.about['name'] or 'newpal_mod'}

    def load(self, text):
        problems = self._need().load_json(text)
        return {**self._edited(), 'problems': problems, 'about': self.changes.about}

    def install(self):
        changes = self._need()
        written = self.folder.install(changes.build(), changes.to_json())
        self.dirty = False
        return {**self._status(), 'written': written}

    def restore(self, force=False):
        self._need()
        self.folder.restore(force is True)
        self.dirty = bool(self.changes.count())
        return self._status()

    def export(self, folder):
        changes = self._need()
        return {'written': install.export(changes.build(), self.original_files, folder, self.folder.path), 'folder': os.path.abspath(folder)}

    # --- prediction
    def _hits(self, record):
        """[(script key, damage kind, power)] of the script itself, or of the one used in a fight or by throwing."""
        if formulas is None:
            return []
        starts = [record] if record.kind == 'script' else [
            self.changes.record('script:%d' % f.value[1]) for f in record.fields[1:]
            if f.tag & 0xFFFF == 1 and f.value[0] in (2, 4) and 'script:%d' % f.value[1] in self.changes.base.records]
        seen, found = set(), []
        while starts and len(seen) < 60:
            script = starts.pop(0)
            if script.key in seen:
                continue
            seen.add(script.key)
            for field in script.fields:
                low = field.tag & 0xFFFF
                if low == 0x2015 and field.value[0] in names.DAMAGE and field.value[0] != 0:
                    hit = [script.key, field.value[0], -field.value[1]]
                    if hit not in found:
                        found.append(hit)
                elif low == 0x2001 and 'script:%d' % field.value[0] in self.changes.base.records:
                    starts.append(self.changes.record('script:%d' % field.value[0]))
        return found[:12]

    def predict(self, key, strength, spirit, mp, target, defence):
        """Damage before and after the edits. target: key of a monster; defence: of the hero a monster hits."""
        changes = self._need()
        if formulas is None:
            return {'rows': []}

        def numbers(record):
            out = {}
            for field in record.fields[1:]:
                if field.tag & 0xFFFF == 0x1001 and len(field.value) == 2:
                    out.setdefault(field.value[0], field.value[1])
            return out

        record, rows = changes.record(key), []
        if names.group(record) == 'monster':
            for kind in (51, 52):
                old, new = (formulas.damage(kind, 0, numbers(r), {41: defence}) for r in (changes.base.records[key], record))
                rows.append({'what': names.DAMAGE[kind], 'old': round(old), 'new': round(new), 'tested': kind in formulas.TESTED})
            return {'rows': rows}
        actor = {29: strength, 35: spirit, 23: mp}
        target_old, target_new = numbers(changes.base.records[target]), numbers(changes.record(target))
        after = self._hits(record)
        everything, changes.edits = changes.edits, {}
        try:
            before = self._hits(changes.base.records[key])
        finally:
            changes.edits = everything
        for n, (script, kind, power) in enumerate(after):
            new = formulas.damage(kind, power, actor, target_new)
            old = formulas.damage(before[n][1], before[n][2], actor, target_old) if n < len(before) and before[n][0] == script else None
            if new is not None:
                rows.append({'what': names.DAMAGE[kind], 'power': power, 'script': script, 'old': None if old is None else round(old), 'new': round(new), 'tested': kind in formulas.TESTED})
        return {'rows': rows}


class Handler(BaseHTTPRequestHandler):
    app = key = None
    lock = threading.Lock()

    def log_message(self, *_):
        pass

    def _send(self, code, data, kind):
        self.send_response(code)
        for name, value in (('Content-Type', kind), ('Content-Length', str(len(data))), ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'),
                            ('Referrer-Policy', 'no-referrer'), ('X-Frame-Options', 'DENY'),
                            ('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def _ours(self):
        return self.headers.get('Host') == '127.0.0.1:%d' % self.server.server_port

    def do_GET(self):
        if not self._ours() or self.path != '/?key=' + self.key:
            return self._send(404, b'not here', 'text/plain')
        with open(PAGE, 'rb') as f:
            self._send(200, f.read(), 'text/html; charset=utf-8')

    def do_POST(self):
        if not self._ours() or not secrets.compare_digest(self.headers.get('X-Key', ''), self.key):
            return self._send(403, b'{}', 'application/json')
        name = self.path[len('/api/'):] if self.path.startswith('/api/') else ''
        act = getattr(self.app, name, None) if name.isalpha() else None
        try:
            size = int(self.headers.get('Content-Length', 0))
            if act is None or not 0 <= size < 30_000_000:
                raise BadChange('不明的要求')
            arguments = json.loads(self.rfile.read(size) or b'{}')
            with self.lock:
                answer = {'ok': True, **act(**arguments)}
        except (BadChange, install.InstallError) as error:
            answer = {'ok': False, 'error': str(error)}
        except BadFile as error:
            answer = {'ok': False, 'error': '檔案內容和預期不同：%s' % error}
        except Exception as error:      # a mistake in the tool: show it, keep running
            answer = {'ok': False, 'error': '工具出錯：%s %s' % (type(error).__name__, error)}
        self._send(200, json.dumps(answer, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8')


def serve(port=0, key=None):
    """(server, address)"""
    Handler.app, Handler.key = App(), key or secrets.token_urlsafe(16)
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    return server, 'http://127.0.0.1:%d/?key=%s' % (server.server_port, Handler.key)


def main():
    server, address = serve()
    print('新仙劍修改工具已啟動。用完後按 Ctrl+C，或直接關掉這個視窗。')
    print('如果瀏覽器沒有自動打開，請開這個網址：\n' + address)
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
