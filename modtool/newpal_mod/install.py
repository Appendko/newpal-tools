"""Put changed files into a game folder and take them out again. The originals are kept in a checked backup."""
import hashlib
import json
import os

from .files import ALL

BACKUP = 'newpal_mod_backup'
STATE = 'installed.json'


class InstallError(Exception):
    """Nothing (more) was written. The text is meant for the user."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def _read(path):
    with open(path, 'rb') as f:
        return f.read()


def _write(path, data):
    """Write beside the file, check, then swap: a crash never leaves half a file."""
    folder, name = os.path.split(path)      # keep the capitals the file has now (Steam: geindex.dat, DVD: GeIndex.dat)
    path = os.path.join(folder, next((n for n in os.listdir(folder) if n.lower() == name.lower()), name))
    part = path + '.new'
    try:
        with open(part, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if _read(part) != data:
            raise InstallError('寫入後檢查不符：%s' % path)
        os.replace(part, path)
    finally:
        if os.path.exists(part):
            os.remove(part)


class Folder:
    """One game folder."""

    def __init__(self, path):
        self.path = os.path.abspath(path)
        missing = [n for n in ALL if not os.path.isfile(os.path.join(self.path, n))]
        if missing:
            raise InstallError('這個資料夾裡沒有 %s。請選有 Palgame.exe（Steam 版是 NewPAL_Release.exe）的遊戲資料夾。' % '、'.join(missing[:3]))
        self.backup = os.path.join(self.path, BACKUP)

    def state(self):
        """What is installed: {'files': {name: digest}, 'mod': text}, or None."""
        path = os.path.join(self.backup, STATE)
        if not os.path.exists(path):
            return None
        try:
            state = json.loads(_read(path).decode('utf-8'))
            new = set(ALL) - set(state['files'])
            if new and set(state['files']) == set(state['originals']) < set(ALL):
                self._take_in(state, sorted(new))
            if set(state['files']) == set(ALL) == set(state['originals']):
                return state
        except (ValueError, KeyError, TypeError):
            pass
        raise InstallError('備份資料夾裡的 %s 壞了。請不要刪除 %s，裡面有原始檔。' % (STATE, self.backup))

    def _take_in(self, state, names):
        """The backup is from an older version that knew fewer files. It never changed the others, so they are originals."""
        for name in names:
            data = _read(os.path.join(self.path, name))
            _write(os.path.join(self.backup, name), data)
            state['files'][name] = state['originals'][name] = digest(data)
        _write(os.path.join(self.backup, STATE), json.dumps(state).encode('utf-8'))

    def originals(self):
        """{name: bytes} of the files without our changes."""
        state = self.state()
        folder = self.backup if state else self.path
        try:
            data = {n: _read(os.path.join(folder, n)) for n in ALL}
        except PermissionError:
            raise InstallError('檔案被鎖住了。請先關掉遊戲。')
        except FileNotFoundError as error:
            raise InstallError('備份不完整，少了 %s' % error.filename)
        if state and any(digest(data[n]) != state['originals'][n] for n in ALL):
            raise InstallError('備份裡的原始檔被改過，為了安全不再繼續。')
        return data

    def foreign(self):
        """Names of files that something else changed after our install."""
        state = self.state()
        if not state:
            return []
        found = []
        for n in ALL:
            try:
                if digest(_read(os.path.join(self.path, n))) not in (state['files'][n], state['originals'][n]):
                    found.append(n)
            except PermissionError:
                pass        # the running game keeps some files locked (all_item.act). Looking is still fine; install and restore stop in _unlocked
        return found

    def _unlocked(self):
        for name in ALL:
            try:
                with open(os.path.join(self.path, name), 'r+b'):
                    pass
            except PermissionError:
                raise InstallError('無法寫入 %s。請先關掉遊戲，並確認這個資料夾可以寫入。' % name)

    def install(self, built, mod):
        """built: {name: bytes}, mod: text of the mod file, kept so that the edits can be shown again."""
        originals = self.originals()
        changed = self.foreign()
        if changed:
            raise InstallError('%s 在安裝之後被別的程式改過。請先還原，或自己處理後再試。' % '、'.join(changed))
        self._unlocked()
        if not self.state():
            if os.path.isdir(self.backup) and os.listdir(self.backup):
                raise InstallError('%s 已經有東西，但不是完整的備份。請先看看裡面是什麼。' % self.backup)
            os.makedirs(self.backup, exist_ok=True)
            for name, data in originals.items():
                _write(os.path.join(self.backup, name), data)
        state = {'files': {n: digest(d) for n, d in built.items()}, 'originals': {n: digest(d) for n, d in originals.items()}, 'mod': mod}
        before = {n: _read(os.path.join(self.path, n)) for n in ALL}
        old_state = os.path.join(self.backup, STATE)
        old_state = _read(old_state) if os.path.exists(old_state) else None
        # the state goes first: with it, every file is known as ours or as an original, also after a power cut
        _write(os.path.join(self.backup, STATE), json.dumps(state, ensure_ascii=False).encode('utf-8'))
        done = []
        try:
            for name in ALL:
                if before[name] != built[name]:
                    _write(os.path.join(self.path, name), built[name])
                    done.append(name)
        except OSError as error:
            for name in done:
                _write(os.path.join(self.path, name), before[name])
            if old_state is not None:
                _write(os.path.join(self.backup, STATE), old_state)
            raise InstallError('寫入失敗，已改回原樣：%s' % error)
        return done

    def restore(self, force=False):
        """Put the originals back and remove our backup. force: also when something else changed the files."""
        if not self.state():
            raise InstallError('這個資料夾沒有安裝過模組。')
        originals = self.originals()
        changed = self.foreign()
        if changed and not force:
            raise InstallError('%s 在安裝之後被別的程式改過，還原會蓋掉那些修改。' % '、'.join(changed))
        self._unlocked()
        for name, data in originals.items():
            _write(os.path.join(self.path, name), data)
        for name in ALL:
            if _read(os.path.join(self.path, name)) != originals[name]:
                raise InstallError('還原後檢查不符：%s。備份還在 %s。' % (name, self.backup))
        for name in ALL + [STATE]:
            os.remove(os.path.join(self.backup, name))
        if not os.listdir(self.backup):
            os.rmdir(self.backup)


def export(built, originals, folder, avoid):
    """Write only the changed files into `folder`, which must not be the game folder. Returns their names."""
    folder = os.path.abspath(folder)
    if os.path.normcase(os.path.realpath(folder)) == os.path.normcase(os.path.realpath(avoid)):
        raise InstallError('不能匯出到遊戲資料夾，請用「安裝」。')
    os.makedirs(folder, exist_ok=True)
    names = [n for n in ALL if built[n] != originals[n]]
    there = [n for n in names if os.path.exists(os.path.join(folder, n))]
    if there:
        raise InstallError('%s 裡已經有 %s，請選空的資料夾。' % (folder, '、'.join(there)))
    for name in names:
        _write(os.path.join(folder, name), built[name])
    return names
