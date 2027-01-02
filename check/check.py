"""Shows what notes/en/ADDRESSES.md says about the running New PAL, DVD or Steam version. Only reads memory.
Compare it with your screen:  python check.py"""
import ctypes as C, ctypes.wintypes as W, subprocess, sys
GAMES = {   # program: money, map, controlled object, objects, page, row, party list, bag list, enemy list
    'Palgame.exe':        (0x505EE0, 0x50B800, 0x50D170, 0x51EDFC, 0x505EDC, 0x5AB000, 0x5C79DC, 0x5CA9D8, 0x5C79E0),
    'NewPAL_Release.exe': (0x531B54, 0x53D064, 0x53A5FC, 0x53E8CC, 0x531B50, 0x581494, 0x599894, 0x59BFB8, 0x599898)}

def report(read, base, addresses):
    """read(address, size) -> bytes"""
    def i32(a): return int.from_bytes(read(a, 4), 'little', signed=True)
    def u32(a): return int.from_bytes(read(a, 4), 'little')
    def records(L):
        n, out = (u32(L) if L else 0), []
        while n and len(out) < 300: out.append(u32(n + 4)); n = u32(n + 16)
        return out
    def fields(r): return [(u32(d), u32(d + 4), i32(d + 8)) for d in records(u32(r + 0x6C))]
    def stats(r):
        f = {}
        for t, k, v in fields(r):
            if t == 0x7F201001: f.setdefault(k, v)
        return u32(r), f.get(17), f.get(16), f.get(23), f.get(22)
    money, map_, hero, objects, page, row, party, bag, enemies = (a - 0x400000 + base for a in addresses)
    h = i32(hero); x = y = None
    if 0 <= h < 1000: x, y = (int.from_bytes(read(objects + 0x48 * h + o, 2), 'little') / 16 for o in (0, 2))
    return dict(money=i32(money), map=i32(map_), tile=(x, y), page=i32(page), row=i32(row),
                party=[stats(r) for r in records(u32(party))],
                bag={u32(r): next((v for t, k, v in fields(r) if t & 0xFFFF == 1 and k == 20), None) for r in records(u32(bag))},
                enemies=[u32(r) for r in records(u32(enemies))])

def find():
    for name in GAMES:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ' + name, '/FO', 'CSV', '/NH'], capture_output=True, text=True, errors='replace').stdout
        if name.lower() in out.lower(): return name, int(out.split('","')[1])
    sys.exit('New PAL is not running.')

def main():
    name, pid = find(); k = C.WinDLL('kernel32'); ps = C.WinDLL('psapi')
    k.OpenProcess.restype = W.HANDLE; k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.c_void_p]
    ps.EnumProcessModulesEx.argtypes = [W.HANDLE, C.c_void_p, W.DWORD, C.c_void_p, W.DWORD]
    h = k.OpenProcess(0x410, False, pid)            # may read, may not write
    if not h: sys.exit('Windows does not let this program read the game. Was the game started as administrator?')
    m = (C.c_void_p * 1)(); n = W.DWORD(); ps.EnumProcessModulesEx(h, m, C.sizeof(m), C.byref(n), 3)
    def read(a, size):
        b = C.create_string_buffer(size)
        return b.raw if k.ReadProcessMemory(h, a, b, size, None) else bytes(size)
    r = report(read, m[0], GAMES[name])
    print(name, 'loaded at', hex(m[0]))
    for key in ('money', 'map', 'tile', 'page', 'row', 'enemies'): print(f'{key:8}', r[key])
    for p in r['party']: print('person   %s  HP %s / %s  MP %s / %s' % p)
    print('         (people missing? open the menu once, then run this again)')
    print('bag     ', len(r['bag']), 'kinds:', r['bag'])

if __name__ == '__main__': main()
