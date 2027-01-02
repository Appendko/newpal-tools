# Randomizer (page 隨機): design, agreed 2027-01-02

A remake of the user's randomizer v7 inside the tool, **without its "same length name" limit**: any fitting
thing can replace any other, the tool rewrites the text. The result is a normal list of changes, so it can be
looked at, edited, saved as a mod file, installed and restored.

- Same seed + same settings + same game version = same changes. Each group has its own random stream
  (seed text + group name), so switching one group off does not change the others.
- Lists are hidden until the player asks (spoilers).
- One switch for each group. Strength: mild / normal (the ranges of v7) / wild.
- "biased" below = a + (b - a) * r ** 2.5, r from 0 to 1: small numbers are more common.

## Rules of v7 (normal strength)

| Group | Rule |
|---|---|
| Monsters in fights | GFight2, 3, 4 (not GFight1). Every monster is replaced by another with a rank near its own (`rank_range`, `except_lst` in randomize_enemy.py, ranks in `gmon_rank_lst`). Keep the last digit (place in the fight). Field 2048 after it gets the same new number and its own x / y offsets (`gmon_offset`). 蛇女靈兒 (184) stays |
| Steal and drop | Steal 1 (204-206), steal 2 (207-209), drop (210-212): random thing, 1-3 pieces. Money to steal (201-203) becomes a free steal place. Pool: item list without 金蠶王. First repair 小狐狸精 (1594): 忘魂花 x 1 in both steal places |
| EXP | All monsters give 0 EXP. 金蠶王 (script 4038) gives 3 levels. Level records above 60 levels from the start give no level. Level-up stat gifts of 靈兒 and 月如 in spell scripts (200B, 2001 / 2002) become 0 |
| Shops | 22 shops (`shop_params`), pool without 蠱卵, 金蠶王, 傀儡蟲. Fixed: 傀儡蟲 in the 苗疆 Gu shop, 木劍 at the carpenter ten years ago, 金蠶王 in five shops |
| Prices | By the shop where the thing is first sold (`shop_params`): 餘杭 200-1000, 蘇州 800-4000, 白河村 1200-6000, 揚州 1600-8000, 長安 2000-10000, 苗疆 and dream 3000-15000; sold nowhere 200-1000. 金蠶王 65535, 傀儡蟲 2025. Everything can be sold |
| Equipment | Each stat line gets another stat: 武術, 靈力, 防禦 5-300, 身法, 吉運 5-200, biased; no stat twice on one piece; a sixth line is 毒抗 -100 to -50. Description rewritten |
| Medicines | Things that heal both on the map and in fights: 10-999, same kind (體力, 真氣 or both), same number in both places. Description rewritten |
| 煉蠱 | Eggs hatch a random thing (not an egg). The brewing list (204D in script 77777) is shuffled; 引路蜂, 傀儡蟲, 十里香, 驅魔香, 金蠶王 stay |
| Starting skills | Random, no skill again for the same hero. 李逍遙's 氣療術 becomes 飛龍探雲手. Limits: 逍遙 1, 靈兒 4, 月如 2, 阿奴 4; the rest of the lines become EXP lines. Only 靈兒 and 巫后 can get 夢蛇 (6951); only 逍遙 御劍術-class 6405, 6406 and 飛龍探雲手 6252; only 月如 6355. No skills for the helpers 2005-2007 |
| Skills by level | One new skill every 3rd level up to level 60 from the start, for 5 heroes. The old skill lines are removed |
| Taught skills | Every "learn" step in scripts (2045): random from the hero's own pool |
| Skill power | Attack skills with MP over 1: MP 5-99, power 5-100, biased |
| Free Gu skills | 爆炸蠱, 三屍咒, 萬蠱蝕天 use up nothing |
| Things from events | A thing given by an event (and by scripts 5001...) whose name stands in the text of the same event: another thing, and the text changed. Sets of 2-5 for some. Not the 引路蜂 with 3071 in talk1, not events with more than 10 gifts, not "take away" |
| Luggage | 包袱 (script 4218) gives 十里香, 驅魔香, 生鏽鐵劍, 引路蜂, 金蠶王 x 1; the text says so; 十里香 and 驅魔香 are never used up |

## Differences from v7

- No name length limit: names of 1 letter (酒, 蠱) also take part, text lines are made longer or shorter.
- A number in the text ("兩個...") is written only when more than one is given.
- Special fights with story steps keep their monsters (the tool never changes them).
- Seed, strength, switches, hidden lists.

- Equipment: the number of stat lines changes too (normal: -1 to +2, 1 to 5 lines; wild: 1 to 5, sometimes 毒抗). Asked by the user.
- Medicines: 體力, 真氣 or both is random; 1 in 4 (wild 1 in 2) also cures one or two poisons in fights (steps taken from 鬼枯籐). Mild keeps the kind.
- Lines are really added and removed: no spell line turned into an EXP line, the 10 old level skills are taken out.
- No goods for sale more than once in a shop. Notices "learns ..." follow the new spell when the event runs the teaching script.
- Gifts that a later event tests for or takes (`ASKED` in randomize.py) stay, except in chests (events from 7000 on).
- 22 records are left alone: 6 story fights in GFight3, 16 monster actions in GFight4 (v7 changed these).
- 金蠶王 has a second script for fights (49), which v7 left at 1 level; both give 3 levels now = the growth of 3 level-ups and exactly one spell (seen on the map and in a fight).
- Confirmed by the user: starting skills and the fixed 飛龍探雲手 stay (the game is built on stealing); money to steal is not needed.
- 包袱, decided by the user (different from v7): 500 文, 手卷, 引路蜂, 驅魔香, 十里香, 金蠶王, 煉蠱皿 (for 生鏽鐵劍). New lines by the user for 李逍遙 (flag 1537 off) and 林月如 (flag 1537 on); one of them is shown. Both seen on the DVD screen.
- 引路蜂 is never used up (v7 left it used up). The program gives one back when it finds no way out (0x4484A6), so there the count grows by one; therefore it cannot be sold. Seen: map 325 to 88 keeps the count.
- Rule number 2 since the fix of the event tables (2027-01-02): version 1 (303ac4b) could not start a new game and had chests that never gave a thing with a longer name.
- How it is kept: a layer between the original files and the edits (`Changes.ground`); the mod file holds only seed, strength, groups, rule number and a check number.

## Not promised

A seed is not proved to be finishable. Later, only if asked: map exits, chests on other maps, new items.
