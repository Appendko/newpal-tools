# Memory addresses of 新仙劍奇俠傳 (New PAL)

For tools that read the game: practice helpers, overlays, autosplitters, programs that let an LLM play. Only numbers we found ourselves are listed, no game files.

| | DVD version | Steam version |
|---|---|---|
| Program | `Palgame.exe`, 1,318,912 bytes, 2004 | `NewPAL_Release.exe`, 1,429,504 bytes, 2021 |
| Loaded at | always 0x400000 | a changing place. Real address = address below - 0x400000 + where Windows loaded the program |

**In Cheat Engine** you can write the program name plus an offset, and it finds the place by itself, also after a restart. Offset = address in the table - 400000 (all hexadecimal). Example, money:
- Steam: table `0x531B54`, so `NewPAL_Release.exe+131B54`
- DVD: table `0x505EE0`, so `Palgame.exe+105EE0`, or just `505EE0`

**What is listed.** Only addresses confirmed in the running game. An empty cell means: that version has no such address.
- **DVD:** our own mod used the address while the game ran, and the game and the screen agreed. The two question addresses were also found by searching memory (2027-01-01).
- **Steam** (2027-01-01, keys pressed for real): we searched the game's memory for what we knew from the screen, the save files and the DVD version, over several saves or key presses. The search led to the address listed. Where other places fitted too, the table says so. Two were confirmed by writing instead: with fast mode 1 a shopkeeper's talk ended by itself in 0.3 s, with 0 it waited; with other frame times the game ran slower as calculated. All others were only read.

Nothing here has been checked through a whole playthrough yet. Found a mistake? Please tell us, with your game version and what you saw.

## Basics
| DVD | Steam | What |
|---|---|---|
| 0x505EE0 | 0x531B54 | money, int32 (most 9999999) |
| 0x50B800 | 0x53D064 | map number |
| 0x50D170 | 0x53A5FC | index i of the character you control. Steam: 0x53CAB0 always held the same number |
| 0x51EDFC | 0x53E8CC | map objects, 0x48 bytes each: X, Y in pixels as uint16 at this address + 0x48*i. Tile = pixel / 16 |
| 0x50D17C | 0x56F7A8 | story flags, 0x800 bytes; flag n = byte n/8, bit n%8. 3002 / 3003 = 驅魔香 / 十里香 works (3003 stays on after the time is up, see `FINDINGS.md`) |
| 0x56AB80 | 0x56F334 | incense: time left, 30 per second, 0 or less = none |
| 0x519DD8 | 0x53A600 | milliseconds per frame, normally 35. Writing a bigger number slows the game down (70 = half speed) |
| 0x51CCF8 | 0x53A61C | 1 = double walking speed (R key) |
| 0x56AC90 | 0x56FFC8 | 1 = fast mode: talk runs by itself. Normally 0, tools can switch it on by writing 1 |

## Walls and exits
| DVD | Steam | What |
|---|---|---|
| 0x519B48 | 0x53CCE8 | pointer to the map grid: uint32 per tile, grid[y*width + x]. Blocked if value & 0x40800000. A character covers tiles x and x+1 |
| 0x519B30 | 0x53CCD0 | grid width |
| 0x519B34 | 0x53CCD4 | grid height |
| 0x50ECA0 | 0x53CC9C | list of triggers (exits, events): +0 next, +4 number, +8 talk number, +0x10 flag that switches it off |

## Party, bag, enemies (lists, see below)
| DVD | Steam | What |
|---|---|---|
| 0x5C79DC | 0x599894 | pointer to the party list. After loading a save it can be empty or miss people until the menu or a battle opens (both versions). Steam: 0x59BF48 and 0x59BF4C lead to the same people |
| 0x5CA9D8 | 0x59BFB8 | pointer to the bag list |
| 0x5C7AB8 | 0x59A2E8 | list of Gu eggs (the list itself, not a pointer). Steam: 0x59A2F4 fitted too |
| 0x5C79E0 | 0x599898 | pointer to the enemy list, in battle |

## What is going on
| DVD | Steam | What |
|---|---|---|
| 0x56AC8C | 0x56FFC4 | 1 = battle, menu or shop |
| 0x50678C | 0x531B80 | 1 battle, 2 menu or shop (on the Steam title screen also 2) |
| 0x519540 | 0x5628E8 | script running, uint16, 0xFFFF = none |
| 0x5C7A74 | 0x599934 | 2 = battle waits for a command |
| 0x5C7A80 | 0x59993C | whose turn in battle, 0 = first |
| 0x5AA878 | 0x581458 | battle: chosen row in the open list (magic, items), 3 a line. DVD: also the command buttons. Steam: 0x58153C remembers the last row after the list closes |
| | 0x581484 | Steam: row of the chosen button, 0 to 4, for the first person; +4 second, +8 third person. Buttons: 自動 攻擊 / 物品 法術 / 合體 / 防禦 裝備 / 投擲 逃跑 |
| | 0x581478 | Steam: column of the chosen button, 0 left, 1 right; +4 second, +8 third person |
| 0x5C7A88 | 0x599944 | battle: chosen target |
| 0x5670F4 | 0x53CD58 | list of answers to a question, 0 = no question. +4 next answer |
| 0x56AC54 | 0x53B860 | chosen answer, 0 = first |

## Menus and shops
| DVD | Steam | What |
|---|---|---|
| 0x505EDC | 0x531B50 | page: -1 none, 0 main, 1 status, 2 magic, 3 items, 4 use, 5 equip, 6 system, 7 save, 8 load, 9 quit, 10 Gu pot, 11 buy, 12 sell, 14 title. The menus of the Steam version look different, but the page numbers are the same |
| 0x5AB000 | 0x581494 | row. Steam main menu: 0 use item, 301 Gu pot, 1 load, then the others; on the right 3 equip, 4 magic for the first person |
| 0x5AB004 | 0x581498 | person |
| 0x5AB008 | 0x58149C | step: 1 list, 2 person. Magic: 3 list, 4 target. Steam Gu pot: 4 = looking into the pot |
| 0x5AB020 | 0x5814AC | item under the cursor |
| 0x5CA9DC | 0x59BFBC | pointer to the list of a shop page. Keys: 9 price, 21 picked; while selling also 20 = how many are left. While selling, the bag itself lies here |
| 0x5AB02C | 0x581554 | sum picked but not final |
| 0x5AAC48 | 0x581518 | first thing in the Gu pot |
| 0x5AAC4C | 0x58151C | second thing in the Gu pot |

## Why two cells are empty
- **Battle buttons (only Steam):** the DVD version keeps the chosen button in `0x5AA878`, the same number it uses for the row in the magic and item lists. The Steam version has other buttons, in two columns, and keeps a row and a column for each person; its lists use `0x581458`. Probably the battle screen was remade for touch screens, but that is our guess.

## How the lists work
All numbers are 32-bit, little-endian.
- **List:** +0 first node, +4 how many.
- **Node:** +4 the record, +16 next node (0 = end).
- **Record** (person, enemy, item): +0 number, +8 / +12 X / Y in battle, +0x6C pointer to a list of its fields.
- **Field:** +0 type, +4 key, +8 value.

| Record | Field type | Key | Value |
|---|---|---|---|
| person, enemy | 0x7F201001 | 16 / 17 | most HP / HP |
| | 0x7F201001 | 22 / 23 | most MP / MP |
| | type & 0xFFFF = 0x1001 | 0xDC | one spell the person knows |
| | type & 0xFFFF = 0x1001 | 0xDD | one thing the person wears |
| item | type & 0xFFFF = 1 | 20 | how many |
| item | type & 0xFFFF = 1 | 9 | full price (selling pays 3/4, rounded down) |

The same in both versions. Always stop after a sensible number of nodes: while a map loads, a list can be half built.

## Example (Python, Windows, reading only)
`read(address, size)` stands for ReadProcessMemory; for Steam add (load place - 0x400000) to the fixed addresses, not to pointers you read.
```python
def u32(a): return int.from_bytes(read(a, 4), 'little')
def records(L):
    n, out = u32(L), []
    while n and len(out) < 300: out.append(u32(n + 4)); n = u32(n + 16)
    return out
def fields(rec): return [(u32(d), u32(d + 4), u32(d + 8)) for d in records(u32(rec + 0x6C))]
party = [{k: v for t, k, v in fields(p) if t == 0x7F201001} for p in records(u32(0x5C79DC))]      # DVD
print([(p[17], p[16]) for p in party])      # HP, most HP
```
## Steam saves
The Steam version keeps its saves in `Documents\My Games\NewPAL`, not in the game folder. `0.sav` is the autosave: the game rewrites it by itself (when a battle starts, and at other times too), so copy the folder before you experiment.

A small ready example: [check.py](../../check/check.py).
