# New PAL .dat formats

[Index](README.md) | [繁體中文](../zh-TW/DAT_FORMATS.md)

Labels: DATA = checked over the whole file, CODE = read from the DVD program, GAME = seen in the running game, GUESS.

## State
| File | Content | State |
|---|---|---|
| talk1-8.dat | event scripts | structure complete; of the 135 used commands 117 are read in the program or seen in the game, 18 known only from the files, none guessed: [STORY_COMMANDS.md](STORY_COMMANDS.md) |
| path1-8.dat | walking scripts of people and monsters | complete: structure and the meaning of every used command |
| GFight1-4, gmon, gitem, gmagic, glevel, ghero, gmap, GeIndex | records, index in GeIndex | structure complete; 75 of 86 field kinds have a name, none of them guessed any more; the other 11 are text, numbers, headers or unused |
| Fame | 1024 zero bytes | done: written as zeros, read and thrown away. A leftover, nothing in it |
| maps.dat | people, map settings, music, names of maps | the parts New PAL uses are known, see below; 5 parts are leftovers of SWD3, not read to the end |
| gmap.dat | fight backgrounds | complete |
| namex.dat | 7,100 names of people by number | complete |
| Data/mcache.dat | list of the 24 map pictures kept unpacked in Data/N.cm | complete except the third number |
| path9, path10 | no scripts in them | done |

## talk1-8.dat — DATA
- 0x000-0x1FF: an old DOS program header (MZ); its size field holds the size of the file (bytes in the last block of 512, number of blocks), but the game also runs with a wrong one. 0x200: place of event (number % 1000); number 1000, 2000 ... at 0x11A0. **The table has 701 entries in talk1 and talk4, 1001 in the others**: it ends where the first event begins. In talk1 that is event 100, the start of a new game. A tool that takes its bytes for table entries makes new games stop at map 501 (GAME). Every offset counts from 0x200. File = number / 1000 rounded up.
- Then commands without gaps: word number (bits 14-15 are marks the game sets while running), then values. Texts are Big5 and end with %Q, nothing is added after it.
- Lists: 20, 169, 109, 116 carry a count; 23, 24, 63 end with the word FF00; 41, 87, 203 are jump lists ending with FF00FF00; 133 ends with 0.
- Check: all 8 files read to the last byte, 107,646 commands, 135 different ones used (the program knows 246). 4,880 of 4,892 jumps land on a command.
- No table entry points into the middle of a command (the 12 named here before were bytes behind the short tables).
- 90 = text of a chest: person, frame, width, height, text. Width = 2 for each Chinese letter, height = 2 for each line (all 885, DATA). Too narrow: the text comes again and again and the thing is never given (GAME).
- 182 = give money, big number (only in the Steam version: 30,000 in event 612, DATA).
- 7, 8, 9, 80, 104 set options for the NEXT text only. 8 = closes by itself after that many frames (GAME).
- 1024 ... 1025 = do several commands in the same frame (CODE).
- 52 = colour: from r g b to r g b in n frames (-30 = black), 53 waits for it. 67 = wait in milliseconds (CODE: compared with the clock of the main frame).
- 777: 2000-3000 = fight of that number, 0xE290 and up = shop, others are carried out at once without a fight (CODE).
- Money: 779 (0,0) copies it to variable 0, 30 adds, 31 takes away (not below 0), 33 jumps if it is not more than a number, 779 (0,1) copies it back. Amounts are signed 16-bit numbers, so 32767 is the most: 40,000 taken away gave 25,536 more (GAME). The story gives 60,000 as 30,000 and 30,000 (event 612).
- Values of people (197-203): who, which (1 or 2), number. 29-33, 181-185, 782, 783: script variables at 0x50F1B8.

### Mistakes in the game's own files — DATA
- Event 1066 (talk2, 守衛：族長還沒開完會嗎？): with flag 155 on it jumps to 0x62A, inside the table of places. Flag 155 is set in event 1069 (麒麟老人). The same in Steam's original file. No person using this event was found in maps.dat or in the scripts, so perhaps never reached. Not tried in the game.
- 11 jumps of command 200 in talk3 and talk4 go to wrong places.

- Event 1400 (引路蜂商人 in 試煉之窟, price 64,000): the price is over 32767, so the check reads it as a negative number and always says you have too little money. You can never buy there. CODE and DATA, the same numbers in Steam's file; not tried in the game.

### Story battles — DATA + CODE
Numbers 2801-2851. They start with the same command 777 as walking monsters, so by the same way through the main frame: the Esc crash (GLITCH_CAUSES.md) applies to them (GAME, fight 2808).
No fleeing: each of them sets mark 3 and switches 9 and 16 (2840: only 16). Three more story fights have ordinary numbers, allow the flee roll and do not ask who won: **2024** (event 164), **2125** (event 620, 黑蜘蛛), **2314** (event 1102, 黑苗士兵). DATA.
Usual order: last text, wait 100 ms, fade to black in n frames, 777. Fade length in frames (about 28-30 a second) + other waits in ms:
| Fight | Event | Frames | Wait ms |
|---|---|---|---|
| 2801 | 103 | - | 600 |
| 2802 | 135 | 6 | 100 |
| 2803 | 152 | 6 | 0 |
| 2804 | 3527 | 6 | 100 |
| 2805 | 3527 | 5 | 100 |
| 2807 | 168 | 3 | 100 |
| 2808 | 185 | 30 | 100 |
| 2809 | 183 | 3 | 100 |
| 2810 | 222 | 3 | 100 |
| 2811 | 222 | 3 | 2000 |
| 2812 | 222 | - | 0 |
| 2813 | 225 | 10 | 1000 |
| 2814 | 226 | - | 0 |
| 2815 | 232 | 6 | 0 |
| 2816 | 309 | 30 | 400 |
| 2817 | 310 | 6 | 100 |
| 2818 | 328 | 30 | 100 |
| 2819 | 501 | 3 | 0 |
| 2820 | 600 | 6 | 100 |
| 2821 | 619 | 12 | 100 |
| 2822 | 621 | 6 | 100 |
| 2823 | 621 | 6 | 0 |
| 2824 | 1013 | 3 | 100 |
| 2825 | 1015 | 3 | 400 |
| 2826 | 1019 | 6 | 0 |
| 2827 | 1020 | - | 0 |
| 2828 | 1020 | - | 0 |
| 2829 | 1020 | - | 0 |
| 2830 | 1020 | - | 0 |
| 2831 | 1020 | - | 0 |
| 2832 | 1020 | - | 0 |
| 2833 | 1020 | - | 0 |
| 2834 | 1055 | 6 | 350 |
| 2835 | 3056 | 3 | 700 |
| 2836 | 1475 | 20 | 0 |
| 2837 | 1069 | 6 | 100 |
| 2838 | 1102 | 3 | 100 |
| 2839 | 1075 | - | 0 |
| 2840 | 1111 | 6 | 100 |
| 2841 | 1111 | 20 | 100 |
| 2842 | 1156 | 3 | 1500 |
| 2843 | 1165 | 6 | 100 |
| 2844 | 1170 | 6 | 200 |
| 2845 | 1170 | - | 0 |
| 2846 | 1172 | - | 0 |
| 2847 | 1192 | 6 | 0 |
| 2848 | 1130 | 6 | 200 |
| 2849 | 312 | 15 | 900 |
| 2850 | 1311 | 20 | 200 |
| 2851 | 1311 | 6 | 200 |

Only the last 9 commands before the fight are looked at; "-" = no fade there.

## path1-8.dat — DATA, meanings CODE
Interpreter 0x40D36D, 50 commands (0-49), all read.
- Old DOS header, then dwords from 0x200: slot 0 = 100, slots 1...; offsets count from 0x200. Number 1-2000 = path1; then 300 a file: 2001-2300 path2, 2301-2600 path3 ... 3501-3800 path7, 3801-4000 path8. path9 and path10 have no scripts.
- Words: command, values, jump targets as dwords. 0xFFFF = end; reached inside a script it starts again from the top.
- Check: 8 files read to the last byte, 158,432 commands, 51,284 jumps, none off.
- maps.dat: word 8 of a 26-byte record = the walking script (word 7 = event).
- Live object (0x51EDF8 + 0x48 * n): +0x14 place in the script (words), +0x18 script number, +0x1E wait.
- Mistakes in the program, in commands the files do not use: 11 steps on by one word instead of two; 44 never ends.

### How a monster behaves
Every monster script (2001-3800) is the same pattern: at each waypoint look for the hero, else walk to the next one.
1. Look: only if flag 3010 is on (events switch it off for some scenes). Distance to the hero in a straight line, walls do not matter.
2. Near enough: all use one shared piece at the end of the file: run to the place where the hero is NOW, arrive, start again from the top, so look again.
3. Else walk to the next waypoint. **It does not look while it walks.** GAME, map 224: hero kept 5 tiles away (sight 8) for 1.9 and 3.1 s while it walked, no reaction; it ran only after arriving. On that map monsters were walking 81% of the time.
4. 驅魔香 (flag 3002): it finishes its walk, then stands at the waypoint. GAME, map 224: 14 of 14 stood still. Touching one was not tried.
5. 十里香 (flag 3003): sight is exactly doubled.
6. **No way to the hero: it is put on the hero's place at once, through walls.** GAME, map 325: 3 of 3, 3-4 tiles in one frame (the hero had been put on a walled tile by writing memory). With a way open it walks.

Sight in tiles (doubled with 十里香), number of monsters: 15: 585, 6: 514, 8: 457, 5: 64, 7: 58, 10: 34, 4: 4.
Maps with sight 15: 17 18 25 26 61 63 77 101-120 133 185 186 192 193 195 277 278 280-282 298 299 395-399 402 403 498 499 522 523 535-547 567 569 (some of 81 86 87 323).
Maps where monsters have no waypoints, so they look all the time: 324 325 326 441-445 498 499 505 510 513 (on some of them only some monsters).

## Record files: GeIndex, GFight1-4, ghero, gmon, glevel, gitem, gmagic, gmap (2027-01-01, DVD)
All ten files read to the last byte, 3,733 records; every record is where GeIndex says. CODE + FILE.
- A file = 0x200 bytes header, then records without gaps. Record = fields up to tag 7F00FFFF. Field = one tag (dword) + values.
- Tag `7F n0 kkkk`: n dwords follow (n = 0-7). `7FF0 kkkk`: dwords up to the next tag. `7FF2 kkkk`: Big5 text, ends %% or %Q directly before the next tag.
- First field = kind and number of the record: 0000 thing or spell, 1000 hero, monster or level, 2000 script, 3000 map.
- GeIndex: count (86), then pairs (4, tag); then count of groups; each group: count, then per record 16, tag, number, place (counted from 0x200), file (0-3 GFight1-4, 4 ghero, 5 gmon, 6 glevel, 7 gitem, 8 gmagic, 9 gmap). A changed file with moved records needs a new GeIndex; the program seems to make one itself when it is missing (CODE, not read to the end, not tried).

### Numbers in things (tag 0001: number, value)
0 target (1 a fallen friend, 3 all) | 1 script outside fights | 2 script in fights | 3 script when worn | 4 script when thrown | 5 MP (spells) | 6 uses per piece | 7 uses so far | 8 bits: 1 can be sold, 2 can be thrown (for spells: on enemies), who: 0x80 李逍遙, 0x40 趙靈兒, 0x20 林月如, 0x10 阿奴, 8 snake 趙靈兒 | 9 price | 61439 = none.
Checked: sell bit = has a price in 247 of 252, throw bit = has a throw script in 241 of 252.

### Numbers in people (tag 1001)
4 top level, 5 level, 10/11 EXP needed/now, 16/17 max HP/HP, 22/23 max MP/MP, 29 武術, 35 靈力, 41 防禦, 47 身法, 53 吉運, 59 65 71 77 83 89 damage taken in % from poison, wind, thunder, water, fire, earth, 95 靈力 used by spell-like attacks of monsters (kinds 61-67; the same as 35 in all 160 monsters). Each has its bonus from clothes and spells under number - 3.
180 turn script = the moves of a monster (MONSTER_MOVES.md; CODE), 181-189 other scripts, 190 EXP given, 219 money given, 203 money to steal, 206 + 205 first thing to steal + count, 209 + 208 second thing (stolen or dropped), 212 + 211 dropped only, 101 may flee at this % of HP, 107 chance in % to act one more time in the same round (sets status 9; CODE), 125 靈葫 points, 220 spell, 221 worn thing.
glevel 200000 + 100 * hero + level: what the level adds.

### Script fields known so far (tag 20xx)
01 run record | 0B who, number, amount: change a value | 11 who, status, on/off | 13 switch a mark on/off (see "One fight, step by step") | 14 place of an enemy or hero | 15 kind of hit, amount | 18 test, round, record: at a round | 1A steal | 1E op, variable, value (0 set, 1 add, 2 subtract, 3 multiply, 4 divide, 5 rest, 6 random below value, 10+n read number n of a fighter) | 1F test (0 divisible, 1 less, 2 more, 3 equal), variable, value | 22 is it this person | 24, 25 move, change look | 29-35 speech box | 41 thing or money | 45 hero learns spell | 4D-4F, 53 combining tables | 05 enemy, place | 7FF2F036 music.
Of 86 kinds 75 have a name, listed in [STORY_COMMANDS.md](STORY_COMMANDS.md); the others are text, numbers and headers, or fields no script uses. Statuses, switches and flags: [STATUS_AND_SWITCHES.md](STATUS_AND_SWITCHES.md).

### One fight, step by step (2027-01-02, DATA over all 397 fights 2001-2851; CODE where noted)
A fight is one record of kind 20xx in GFight1-4. The event command 777 names its number. The game runs its steps from top to bottom when the fight opens. Example 2808 (狐妖女):
| Step | Values in 2808 | Meaning |
|---|---|---|
| 2000 | 2808 | number of the fight |
| 2014, 8 times | (7, 268, 268) | place 7 is at x 268, y 268. Places 0-2 = party, 4-8 = monsters |
| 2010 | 1602 | script run for every round (CODE); 1602 in 385 of 397 |
| 201B, 17 times | (9, 1) | switch 9 on. See below |
| 2005 | (0, 0) (1, 1) (2, 2) (267, 7) | who stands where: 0, 1, 2 = party; monster 267 on place 7 |
| 2048 | (3, 267, 2, 25) | moves the picture a little: who, 2 = x / 3 = y, amount (DATA) |
| 201D, 201E | (6, 0, 100) | prepares the random numbers: 6 = random, number 0, below 100 |
| **2013** | **(3, 1)** | **mark 3 on = no fleeing. Only in the 50 story fights 2801-2851** |
| 2013 | (0, 1) | mark 0 on = the fight may begin. In every fight |
| F036 | F005_1.mp3 | music |

**Marks** are on/off bits in memory (0x5C73CC), not in the file. Step 2013 (number, 0 or 1) switches one. An ordinary fight has only (0, 1).
| Mark | Meaning | Who switches it on |
|---|---|---|
| 0 | fight runs | the fight record |
| 3 | no fleeing: the roll is skipped | the fight record, 50 story fights |
| 4 | the party fled; asked when everybody is down | the flee roll, or choosing 金蟬脫殼. Never the fight record |
| 1000, 1001, 1002 | the fight is over: won, lost, no winner (acted scenes) | the program |

**Switches** (201B) are the same kind of bit: switch n = mark 1020 + n. The flee script asks 9 and 16; if one is on it says 逃跑失敗！. Switch 9 can also be turned on during a fight: 菜刀婆婆 (2049-2051) uses it to remember that she has talked. Step 2001 in those three fights calls her talk (1653). The other switches are not known.
| | switch 9 | switch 16 | mark 3 | Fights |
|---|---|---|---|---|
| ordinary | 0 | 0 | off | 346 |
| story | 1 | 1 | on | 49 |
| 2840 | 0 | 1 | on | 1 |
| 2024 拯救劉晉元 | 1 | 0 | **off** | 1: the roll can succeed (mark 4 on), the script still says no |

### Combining (煉蠱皿) and 靈葫, all in gitem record 77777
1. 蠱卵 first: always its own result. 2. A fixed recipe for this pair. 3. Groups: table (group a, group b) -> group, step. Place = higher place of the two + step; step +-1000 means: the step of the thing with the lower place. No thing there: the next lower one. Result group above 10 = a fixed thing.
Compared with the table of the chiuinan page (mix.htm): 39 of 39 named recipes. The order of the two counts (CHANCES.md). A recipe listed twice: the first counts (止血草 + 鼠兒果 = 止血草, GAME). New comparison: 1,608 cells right in both orders, 29 in one, 23 in none; 4 of those pairs tried in the game, the rules above were right.
靈葫 gives the most expensive thing not above the points, the rest stays. Examples: 20 金創藥, 52 火蠶蠱, 100 女媧石, 130 隱蠱.

### Fight rules read from the program (CODE unless noted; all chances: CHANCES.md)
- **Steal (飛龍探雲手)**: 1. the first thing, if there is one: it is ALWAYS handed over; the roll 身法/吉運 only decides if the monster's count goes down: chance = thief 吉運 - monster 身法 + 59 %. 2. no first thing (left): money, 70 %, all at once. 3. no money got: second thing, chance thief 吉運 - monster 身法 + 79 %. Always handed over: GAME, 53 of 53 (火蠶蠱). Count staying: GAME, 14 thefts from one charm (GLITCH_CAUSES.md).
- After a win: second thing and drop-only thing with a chance from the party's 吉運 and the monster's level.
- **Monster flees**: HP at or below number 101 %, then 60 / 30 / 20 / 10 % when a hero is more than 7 / 4-7 / 1-3 / 0 or less levels above, then speed.
- **Hero flees**: own 身法 - that of one living enemy: above 30 always, 21-30 80 %, 11-20 70 %, 1-10 50 %, 0 or less never. Each hero rolls.
- **Plain blow**: of a hero 武術 / 0.72 / 吉運 of the monster * (1 - 防禦 / 100), of a monster 武術 / 0.72 - 防禦; +-5 %. Both agree with fights (CHANCES.md).

### Monsters in fights (2027-01-01, DATA)
Script field 2005 (enemy, place): the enemy number is a copy. The record in gmon is number // 10 * 10 + 4 (194-198 are all monster 194). All 378 numbers used fit; 0, 1, 2 are places of the party.

Talk files: the game reads 0x8000 bytes from the start of an event or jump target (CODE, 0x445BA7). The longest original stretch without an end or jump has 18,157 bytes.

## maps.dat (2027-01-02) — DATA; names of flags DATA by comparison with SWD3
How the names were found: SWD3's MAPS.DAT has the same structure, and the Steam version of SWD3 has the same tables as Lua text with names. 1,371 people and 345 maps were compared. New PAL itself was not used to prove each flag.
After the 0x200 header: 25 dwords, place of each part (from 0x200).
| Part | Content | Used by New PAL |
|---|---|---|
| 0 | length | |
| 1 | people and objects, 4,117 records of 13 words, every number is used once | yes |
| 2 | names of music files; music of each map (map, track, track, flags), 523 maps. A map without a line keeps the music | yes |
| 3 | settings of 564 maps, 7 words | yes |
| 4 | start of a new game: map 531, place, script 100 | yes |
| 5, 6, 7, 18, 21, 22 | pointers, 4 heroes of SWD3, random fight areas (only map 37), their chance, prices, map groups | leftovers of SWD3 |
| 8, 17, 19, 23, 24 | not read to the end | GUESS: leftovers too |
| 20 | names of 566 maps | yes |

**Person (13 words):** map, number, look (ACT), movement (QQ), direction, x, y, talk script, path, place in the path, flags, unused, "jumps to a random place every N ticks" (the code is never called).
Flags, same in all 1,371: 1000 picture runs in a loop, 0100 shadow, 4000 can be walked through, 2000 starts when touched, 0002 drawn lowest, 0020 no mouse pointer, 0010 blocks always, 0400 transparent. Same in all but 2-6: 8000 enabled, 0800 turns to the player. Likely: 0001 drawn on top, 0040 item pointer, 0200 smoke, 0004 no touch. 0080 follower of the party (CODE: commands 211/212 look for it).

**Map (7 words):** map, picture number, effects, basic speed (always 4), time per picture (8, some 6 or 15), random fight group (0 everywhere), map group (15 everywhere).
Effects, same in all 345: 8000 clear update, 4000 clouds, 1000 birds, 0800 heat, 0200 weak sight, 0100 snow. Low 4 bits = direction of shadows (104 of 108). In New PAL: heat on 224-228, 271, 272, 276, 298, 299, 353, 798, 799; snow on 187, 191-194, 832; no clouds, birds or weak sight.

## New items and spells — GAME (2027-01-02, DVD)
Possible. A copy of 鹿茸 under the unused number 3028 and a copy of 御劍術 under 6408, with new names, were added and given by an event. Both show in the menus and stay after saving and loading; the spell was cast in a fight (10 MP). Later the same day, all seen on the screen: a new medicine (bought in a shop, used in the bag and in a fight: MP 147 to 185 including what the end of the fight gives, the original gives 36), a new sword (worn, attack 105), a new healing spell (HP 223 to 295, the maximum), two heroes taught by an event, one taught at a level-up, sold to the pawnshop (75 % of the price), kept after saving and loading.
- Record at the end of gitem.dat / gmagic.dat, and one more entry (group, tag, number, place, file) in the same group of GeIndex.dat, with its count + 1. The order of the entries does not matter.
- Items also need a picture: all_item.act has one slot of 44 bytes for every number from 3000 (the slot's number stands at 0x0C + 44 × (number - 3000), at the end of the slot). Unused numbers have empty slots. Copying another item's slot with the new number gives the new item that picture. Without it the game crashes when the bag is opened (0x45C08F).
- Seen on Steam: a new medicine and sword bought or given, used from the bag, worn; a healing spell learned and cast. Not seen there: attacking with the new sword, saving and loading.
- Free numbers between 3000 and 4400: most of them.
- **The number decides what an item is** (CODE): worn on the head 3251-3262, cloak 3201-3210, body 3151-3167, hand 3301-3467, ornament 3051-3075, feet 3101-3113 (0x4ACBF1). Only the hand range has free numbers, so no other new equipment is possible without changing the program.
- Weapon class (0x4AC0F5): sword 3451-3466, blade 3401-3411 (3410 alone is its own class), staff 3301-3304, whip 3351-3353; everything else has no class. The class chooses the picture in a fight, and with no class everyone gets the picture of 李逍遙 (0x4AC17D). A whip or 3410 hits all enemies (0x4AC074).
- Items with a use on the map: numbers 3001-3904 and 3907 act at once and close the bag, all others ask who gets them (0x4ACBB3; GAME on both versions: a copy of 鼠兒果 as 3806 did not ask, as 4308 it asks and gives 36 MP). A copy must stay on the side of its original.
- Acting first: 3951-3959, 4201-4211, 4251-4254, 4301-4307, 4351-4359, 4401-4409 and the spells 6201-6203, 6701-6703, 6751-6753, 6851-6852, 6901-6905 get 5000 added to 身法 for the order of the round (CODE, 0x4ABEF3, 0x4A40E1). New numbers do not.
- 煉蠱皿 takes only the numbers of the original (0x4AB48D).
- Some effects ask for one number: 3901, 3904, 3907, 6152, 6153, 6202, 6253, 6301, 6302, 6305, 6355, 6406, 6951. A copy does not have them.
- Event command 131 (hero, spell) teaches a spell; teaching it again changes nothing (GAME).
- A save with new things in a game without them (GAME): items are gone from the bag, spells are blank places, but changing the weapon while a missing one is worn crashes the game.
- The running game keeps all_item.act locked.

## gmap.dat — DATA + CODE
265 records, one per map. A field with 7 numbers = rectangle x1 y1 x2 y2 + 3 backgrounds; with 3 numbers = the rest of the map. The game takes one of the three with equal chance (0x4B35A0). Background numbers are 15001-15070.

## namex.dat — DATA + CODE
0x200 header, place of each name, names in Big5 ending with %Q. Only one talk command uses it (0x44BB03): it puts the name with the number in a script variable into the text. Many names come from SWD3, many are just "NAME".

## Map files tried on screen (2027-01-02) — GAME
- gmap.dat: background of map 65 changed to 15061: the 狐妖女 fight takes place in the underwater palace.
- maps.dat: effect 0100 on map 100: it snows there.
- An edit shows only when the map is entered anew. Loading a save made on that map keeps the old state (seen on map 66).
- **Saves keep all people** (tested 2027-01-02): with changed position, look and event of people on maps 122 and 124, an old save still shows the old ones, also after leaving and entering the map. A new game shows the new ones. Map effects (snow) show with old saves when the map is entered anew. So the look of person 2201 (map 100) did not show because an old save was used.
- New game: a chest of map 498 turned into 紫蓉 (look 415, event 2308) stands where the file says and opens her talk.
- Look, movement and direction must have a picture together. Look 415 with movement 25 stops the game at the map's entrance: window "Act Err(Misc:newRoleInit)", "設定錯誤 GUID[5] act[415] qq[25] dir[0]".
- Changed but not checked: music of map 1, name of map 66.
- 引路蜂 (3901) is used up when it leads the party out (map 325 to 88: 1 to 0, GAME). When there is no way out the program gives one back (0x4484A6, CODE; count unchanged in GAME).
