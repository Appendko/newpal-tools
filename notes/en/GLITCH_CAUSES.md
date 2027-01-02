# Why the New PAL glitches work (2027-01-01)

[Index](README.md) | [繁體中文](../zh-TW/GLITCH_CAUSES.md)

Version: DVD Palgame.exe, tested in a running copy of the game. "Steam has the same" means the data files were compared, not that it was played there.
Labels: GAME = measured in the running game; DATA = read from the .dat files; READ or CODE = seen in the program only; GUESS = not proven; FITS = the code explains what runners describe; OPEN = not explained.
Sources: a PTT post by a runner, the 2:43:15 route (speedrunnote.blogspot.com, 2019-10), the 3:22:57 notes (Bahamut 2417/38476).

## 1. What the game waits for
The main frame (0x4161B1) does one of these each frame. READ.

| Waiting for | How to see it | Ended by |
|---|---|---|
| A fight | 0x56AC88 not 0; list 0x505E80, phase 0x5AA880, person 0x5C7A80 | battle keys |
| A menu or shop | 0x56AC8C = 1; page 0x505EDC, phase 0x5AB008 | Enter, Esc, arrows; an item can also end it |
| A message step | 0x5C73B0 node, first number not 0x7F00FFFF | Enter for 0x7F202032, otherwise time |
| A talk window | inside its own loop 0x41F580, with its own keyboard read | its own keys |
| A script | 0x519540 not 0xFFFF; 0x519530 = 0 means the script is not loaded yet | the script itself; it first waits until the hero stands exactly on the grid |
| The player on the map | 0x519540 = 0xFFFF, 0x56AC8C = 0, 0x56AC88 = 0, 0x50F7A0 = 0 | walking, menu key |

- A script does not move while a menu or fight is open. READ.
- The incense time does not count down while a menu is open. READ.
- When the incense runs out, the end message waits until no script runs. READ.

## 2. The structures behind it
- **One script slot** (0x519520, 0x48 bytes): script number, position, owner. Starting a script writes over it; there is no queue. READ.
- **One parking place** (0x5B31C0): when a script opens a shop, the slot is copied there and brought back later (0x4953CE, 0x495489). READ.
- **Menu gate** (0x49C49E): the menu key works if no script runs OR the incense flag (16) is set, and in both cases only while **no message waits for Enter**. So during an event the menu opens only between two steps. GAME.
- **Fight and menu states** are parked in a list at 0x5C72F0. Three lists are not parked but stay live: party (3), bag (0x1E), shop goods (0x1F). A normal fight end keeps them too. READ.
- **Shortcut flag 0x5AB034**: set to 1 when S, W, E or T opens a page or list in a fight. Only Esc in a list or menu clears it. A load does not clear it. GAME.
- **Shop goods** *(0x5CA9DC): the sell page moves the bag into this list. Closing with Esc calls 0x482F00, which moves it back and undoes money not confirmed. GAME.

## 3. Causes
### 木劍取消, UBW, 劇情 SKIP — GAME
Incense lets the menu open during an event. Using an item writes its own script into the single slot. The old event is not finished, only forgotten: what it did stays, what was still to come never happens.
Tested with a shop event (2019): frozen at step 84, 木劍 used, the slot changed to 1123 (the sword's own script), the shop never opened. Without incense the menu did not open during the event.
UBW (repeated pick-up) is the same cut. Measured on 化屍水 (object 7147): step 66 gives the item, step 72 removes the object, **one frame** apart. Esc in that frame, then any usable item (驅魔香 here): 2, 3, 4 化屍水 and the object is still there.

### 木劍飄移 — GAME
On the frame the menu closes, the hero may still start a step if a direction is held. The item's event is already in the slot, but it first waits until the hero stands exactly on the grid. So he moves exactly one tile. Measured with Left and Up. Since the slot is taken, a trigger on that tile should not start (FITS).

### 大衛魔術 — GAME
After a fight the monster's event continues and asks flag 3001: 1 = won, remove the monster; 0 = put it back. Closing **any** menu also sets flag 3001 to 1. With incense, a menu opened while that event waits (step 26) freezes it; on closing, the event believes the fight was won. The monster disappears without a win.
The window is one frame, right after the fade: a fresh key press is needed, holding does not count. One frame late and the monster is back. E and Esc both worked here.
Use E: a late Esc can crash the game, see the Esc crash below.

### 次元物品欄, 買一送一, 異常進貨, 期貨交易 and the two money tricks — GAME
The quick item menu is indeed the cause, but not as "the menu is sent into the shop". A small mark (0x5AB034) set by the hotkey stays behind, and the shop reads the same mark when Esc is pressed.
- Any of S, W, E, T sets it; no item has to be used or changed. The same list opened through the battle command menu does not set it.
- Esc in the fight clears it. So: open the list by hotkey, choose, never Esc.

### 餵毒 with R — GAME
At the end of each round every fighter's command and target are copied to "last command / last target", then the target is wiped (0xFFFFFFFF). Someone dead at that moment gets no new command, so at the end of the **next** round the old command is copied again, now with the wiped target. R then finds no target and the game fills in the default one: the enemy.
- Needs, step by step (GAME, last boss): 李逍遙 uses the item on somebody of his own side and **falls in that same round**; he is still down when the round ends; revive him in the next round; then press R. At least one more of the item must be in the bag, otherwise R becomes a normal attack.
- **The others can do it only while 李逍遙 is down** (players' rule; GAME: 阿奴 with 李逍遙 standing failed in 3 of 3 tries, her stored command was empty).
- With 天罡戰氣 on, 無影毒 used on himself takes all his HP: item and death in one step.
- **What he wears can spoil it (GAME):** 壽葫蘆 gives 20 HP each round even to somebody who is down, so he stands up again. 七彩玉靈芝 turns poison into HP and did the same for 阿奴.
- Used this way the strong poisons skip the roll and the list of immune monsters: see [CHANCES.md](CHANCES.md).
- **The stored command lasts into the next fight** (GAME, DVD version). The user must still be down when the first fight ends: a teammate finishes it. If he is revived first and gets any command, even defend, that one replaces the poison (GAME). Players report that it is also lost by saving and loading.
- Two at once (GAME): 李逍遙 stored 血海棠 and 趙靈兒 無影毒; the next dragon, 8250 HP, fell in the first round to the two R. Three at once is reported by players for the 菜刀婆婆 fight; not tried.
- **Quick way to fall in one round** (GAME, 3 of 3): he uses 血海棠 on himself, then somebody slower uses 無影毒 on him. Doubled, it takes all his HP.
- He must not defend in that round: defend halves 無影毒 (GAME, once: 2502 of 10008 instead of 5004).
- One R makes the rest of the party repeat as well.
- Control: the same with a harmless item and no death kept the old target (himself).

### Esc crash in 大衛魔術 and at the start of a fight — GAME
A menu and a fight both first make a picture of the map, then throw the map's tile pictures away (0x519B50 = 0; they come back when the menu or fight is over). One main frame does this in order: start the fight the event asked for, then look at the Esc key, then at S W E T. It does not ask again whether something was opened already. Esc newly pressed in the frame a fight starts makes the picture a second time, without tiles: crash at 0x42C2E2.
- Tested by tapping the key every other frame while a fight starts, no incense: Esc crashed 2 of 2, E 0 of 4.
- Keys with the same danger: Esc, / and numpad 7, +, 1 (scan codes 0x01, 0x35, 0x47, 0x4E, 0x4F). READ.
- Why E is safe: when a fight is asked for, the game first starts the screen transition (timed effect 1000) and only then looks at the keys, in the same frame. S, W, E and T ask whether that transition is finished (0x4CF5F0) and do nothing while it runs. Esc does not ask. GAME, 狐妖女 fight, E tapped every other frame, one run each: normal game, no crash; only this check switched off in memory, E crashed at 0x42C2E2, the same place as Esc. S, W and T go through the same check, not run.
- In 大衛魔術 a late Esc meets the monster's next attack, which is such a frame.
- Runners see these crashes mostly as a story battle starts. FITS: a story battle is started by an event in the same way, and that is when runners press the menu key to cancel it. Story battles start by the same command and path (CODE, fade lengths in DAT_FORMATS.md). Tested on 狐妖女 (fight 2808, 2027-01-02): Esc crashed 1 of 1, same address 0x42C2E2; E did not, 0 of 1.

### 死亡回歸 and 金蟬脫殼 — GAME (2027-01-02)
Everybody down: the game only looks at mark 4, "the party flees" (0x5C73CC, bit 4). Set = the fight counts as fled: back to the map, everybody with 1 HP. Not set = title screen. Mark 4 stays on until the fight ends, also over many rounds. Most story events do not ask who won, so they go on.
- **金蟬脫殼:** choosing spell 6202 sets mark 4 by itself (0x4B24C7), before the spell is tried. In a story fight it says 逃跑失敗！, the mark stays. Tested in 2 story fights: 風神龍 (back on the map) and 火神龍 (boss gone, story goes on). Control without the spell: title, in both fights. The heroes' level was too low, so the spell was put in by memory.
- **逃跑 (Q):** the roll sets mark 4 when it succeeds, but fights 2801-2851 have mark 3, which skips the roll: no help there (tested on 火神龍: title).
- **拯救劉晉元 (fight 2024)** is the one story fight with switch 9 on but no mark 3: the roll may succeed, then the flee script itself says 逃跑失敗！ because of switch 9. Same state made by hand in an ordinary fight: 逃跑失敗！, mark 4 on, all die, back on the map with 1 HP. Not tried on fight 2024 itself.
- **黑水鎮 (fights 2049, 2050, 2051, the only ones with 菜刀婆婆)**, explained 2027-01-02, DATA and GAME (DVD; Steam has the same records). At the opening she may say 「嘿．．嘿．．嘿．．又有香甜的人肉送上門來了」 (script 1653). To remember that she has talked it turns on switch 9, which the flee script 7797 also reads as "fleeing fails". So Q still rolls and sets mark 4, then everybody says 逃跑失敗！.
  - She talked in 6 of 13 fights; switch 9 was on in exactly those 6.
  - With her line and a sure roll (身法 300): 2 of 2 flights failed, mark 4 on. With switch 9 put back off by hand: 13 of 13 got away.
  - Mark on, then all three killed: back on the map with 1 HP each (1 run). Control: all rolls failed, mark off, all killed: title screen (1 run).
  - Needed: her line, and at least one member whose roll succeeds. The roll compares with a random enemy, and she is slow (身法 13), so this is easy. Tested in fight 2051 opened from another map.

### 驅魔香 and a story fight — GAME, not reproduced (2027-01-02)
Runners say it often crashes or repeats the fight. 狐妖女 (fight 2808), three timings, one run each: incense ends during the talk, ends in the frame before the fight, burns through the whole fight. Always one fight, no crash.
Seen: the slot is empty for about 0.1 s before the fight opens, and the waiting end script (4996) runs in that gap. No harm in these runs.
GUESS: the crash is the Esc crash above. Burning incense lets the menu key work during an event, so players press Esc there.

### 99 pieces with right + space — CODE and GAME (2027-01-02, DVD)
The shop page routine (0x48D9CB) adds one piece if Right was just pressed. If the confirm key was just pressed and a sum is pending, it makes the sum final and **calls itself again in the same frame** (0x48F1EF buying, 0x48F1BD selling). Both keys still count as just pressed, so: one more, confirm, one more, confirm ... until 99 pieces or the money is gone.
- Buying: one press of both keys in one frame, 酒 3 -> 99, money 430,775 -> 425,015 = 96 x 60. Paid in full, nothing is free.
- **Selling has the same loop, and it is dangerous:** when a thing is sold out the cursor lands on the next one and the loop goes on. One press sold all of 7 kinds (鐵護腕 2, 珍珠 3, 玉鐲 1, 八卦鏡 1, 乾坤鏡 5, 壽葫蘆 6, 聚寶盆 6). Each was run once.

### 大咒蛇 of 蓋羅嬌 — DATA and GAME (2027-01-02, DVD; Steam has the same script)
Every attack script first says "kind of hit, amount" (field 2015 -> 0x5C79F4, 0x5C79F8). Script 1248 (called by 1378) does not. So the hit uses what the last action left there, also from an earlier round. Real 蓋羅嬌 put into fight 2059 of the copy, her turn script 949 set to always choose 1378, heroes at 150 HP, one snake each:
| Last action before the snake | Left in memory | The target |
|---|---|---|
| none | 0, 0 | 150 -> 150 |
| 觀音符 | 0, +150 | 150 -> 266 (full): healed |
| sword blow | 5, 0 | 150 -> 149 |
| 乾坤一擲 | 0, -2500 | 150 -> 0; two more in later rounds, also 150 -> 0 |
How often (DATA): at 4300 HP or more her script rolls below 100 and takes the snake for 35-59, about 25 %; below that about 20 %.
Other attack scripts without the field, not tested: 1104 (金蟾鬼母), 1283 (小巫師), 1416 (水魔拜月教主), 1300 (no user found).

### Boosts kept after fleeing — DATA and GAME (2027-01-02, DVD)
騰雲符 (script 69) and 仙風雲體術 (515) add 100 to 身法 directly (field 200B) and book an undo script (2016: script 1498, 7 rounds). Leaving by fleeing throws the booking away.
- 仙風雲體術, then fled: 身法 54 -> 154, still 154 on the map and in the next fight. 2 casts ordered before that flight, only +100 was seen.
- 仙風雲體術, then won: 54 -> 154 -> 54.
騰雲符 and 夢蛇 (559, undo script 575) are built the same way, not run.

### 30,000 from 雲姨 takes money away — DATA and GAME (2027-01-02, DVD)
Player report: with a lot of money, the gift of 30,000 (劉夫人 / 雲姨 in 長安, event 612) sometimes lowers it.
- Every money event copies the money to script variable 0 (0x50F1B8), changes the variable, and copies it back. The FIRST gift of event 612 forgets the first copy. Result: money = money right after the last money event + 30,000. All other money events of the game copy first (all checked); also the later gifts of 612.
- So you lose what you earned since then by fights and sales, if that was more than 30,000. And if you spent money since then, you get it back.
- This fits the player's words: with more than a million the money can become a low number; with little money it looks right.
- Not a 16-bit overflow: money and variable both have 32 bits (CODE). Measured: 1,234,567, paying the beggar 50 gives 1,234,517, and the variable is then right too.
- The variable is 100 in a new game and is kept in saves (CODE).
- Measured: variable 15,055, money set to 100,000, gift taken: 45,055. The gift part was started from another person in a game copy, and the money was set in memory. Not yet played at its real place.
- To avoid it: before the first gift do anything that gives or takes money by a story event (pick up money, pay the beggar). To use it (GUESS, follows from the above): do such an event while rich, spend everything in shops, then take the gift.

### Not explained yet
crashes with 驅魔香 and a story fight (see above).

### Crash on buying with 蠱卵 in the shop list — GAME
With the glitch active, 蠱卵 left in the shop list crash the game on Enter on a buy page (2 of 2, same address 0x482E93). Eggs have no "picked" number; the selling code checks for that, the buying code does not.

## Steal the same thing again (2027-01-01, CODE and GAME)
The first thing of a monster is always handed over. The roll (thief 吉運 - monster 身法 + 59 %) only decides if the monster loses it. So with low 吉運 against fast monsters the same thing can be stolen again and again. 五毒巨蛇 in normal play: NOT possible, see the last line. After that money (if it has any), then the second thing (腹蛇涎).
Seen: 53 thefts, 53 火蠶蠱.
Tried in the copy (map 224, 血雲霧, 身法 52, one 騰雲符): with 吉運 set to 2 (chance to lose it 9 %) 14 thefts in a row from ONE charm, message 偷到騰雲符 each time, stock unchanged, bag +1 (2 of the 14 bag readings were unreadable at that moment). With 吉運 42 (49 %) the stock went with the first theft, on two monsters. Control: the same charm as second thing with 吉運 5: 7 thefts, 7 times 沒偷到.
How it was set up: 吉運 written into memory; the charm is this monster's SECOND thing by nature, its field numbers were changed in memory to first thing (207-209 -> 204-206).
For Gu: no gain. Untouched snakes, 李逍遙 level 10 with his own 吉運 122, snake 身法 35: 6 of 6 gone after one theft (chance over 100 %). Steal once and leave.
