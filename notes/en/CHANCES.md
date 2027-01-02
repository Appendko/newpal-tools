# New PAL: every chance that matters in play

[Index](README.md) | [繁體中文](../zh-TW/CHANCES.md)

DVD version, 2027-01-01. CODE = read from the program, DATA = read from the .dat scripts, GAME = also seen in the running copy.
"身法 difference" = the actor's minus the target's. Percentages already include the off-by-one of the program.

## Blows
| What | Chance / rule | Basis |
|---|---|---|
| Critical hit of a hero | 15 % on average (10-20 %, a new limit each time). No number of the hero changes it. Exception: 阿奴 with 玄冥寶刀 never gets one | CODE; the roll was counted in the GAME, the damage not |
| Critical damage, normal weapons | exactly 2 x. The program says "2 + random below 1", so the random part is always 0 | CODE |
| 趙靈兒 with a sword or knife | two hits of 40 % each, every hit rolls for itself; critical hit 100 % (2.5 x) | CODE + DATA |
| Whips (all enemies) | 40 % each; critical 90 % (2.25 x) | CODE + DATA |
| 玄冥寶刀 (阿奴, all enemies) | 36 % per hit | CODE + DATA |
| Blow of a hero | (武術 + weapon) / 0.72 / target's 吉運 x (1 - target's 防禦 / 100), then +-5 % (multi-hit and whip versions: +-5 points). Monsters have a 吉運 of about 2 | CODE, GAME |
| Blow of a monster | 武術 / 0.72 - (防禦 + clothes) of the hero, then +-5 %, at least 1. Critical: twice | CODE, GAME (one blow) |
| Sword spells (kind 11) | 7.2 x power + 武術 / 4 + 靈力 / 12, +-5 % | CODE, GAME: 御劍術 98 -> 94-102 (15 casts), 萬劍訣 155.6 -> 148-162 (20 hits) |
| Fist spells (kind 13) | the same x 0.75 | CODE, GAME |
| 武神 (kind 16) | as sword spells | CODE, GAME |
| 酒神 (kind 12) | MP x 9 | CODE, GAME |
| Poison, wind, thunder, water, fire, earth (kinds 21-26) | (7.2 x power + 靈力 / 4 + 武術 / 12) x resistance %. The resistance number (59 65 71 77 83 89) is the share taken: 100 normal, 120 more, 0 immune = 1 damage | CODE + DATA, GAME: 37 hits of all these kinds, all within -4.7 to +4.7 % of the formula |
| Spell-like attacks of monsters (kinds 62-67: poison, wind, thunder, water, fire, earth; 61: no element) | (7.2 x power + 靈力 - 0.72 x 防禦 of the hero with clothes) x resistance %, then +-5 %. 61 has no resistance step. Below 1 it is 1 | CODE; GAME for poison: 14 hits of 水魔拜月教主 on 阿奴 at three levels, all within 5 % |
Where the power stands: gmagic number 2 = fight script; its field 2015 = kind, power (御劍術: 519 -> 11, 10).
| Blow of a monster with the common blow script | 80-89 % normal, else the critical version | DATA |

For heroes 防禦 is subtracted point by point from plain blows, and 0.72 per point from spell-like attacks (before the resistance %); their 吉運 does not protect them from plain blows.

## Order, guarding, extra turns
| What | Chance / rule | Basis |
|---|---|---|
| Order in a round | by 身法. Monsters get -2 to +2 at random, heroes nothing | CODE |
| A hero guards by themselves when hit | hero's level minus monster's: 0 or less 10 %, 1-3 15 %, 4-7 20 %, 8 or more 40 % | CODE |
| 李逍遙 covers a friend | 20 %, when he has at least a third of his HP | CODE |
| Monster acts again | its own number (107) in % | CODE, meaning likely |
| Monster's choice | five slots, 20 % each, chosen by its HP % and MP % | CODE |

## Fleeing
| Who | Chance |
|---|---|
| Hero (each rolls), 身法 difference to one living enemy | 0 or less never, 1-10 50 %, 11-20 70 %, 21-30 80 %, above 30 always |
| Monster wants to flee (only when its HP is below its own limit) | a hero more than 7 levels above 60 %, 4-7 30 %, 1-3 20 %, else 10 %; then speed decides |
CODE.

## Things from monsters
L = 吉運 of all fighters in the party added, divided by 3. It is always 3, so one or two heroes get less.
| What | Chance | Basis |
|---|---|---|
| Money by 飛龍探雲手 (only monsters without a first thing) | 70 % | CODE |
| First thing | always. The monster loses it with 吉運 - its 身法 + 59 % | CODE, GAME |
| Second thing | 吉運 - its 身法 + 79 % | CODE, partly GAME |
| After a win: second thing | 39 + ((L - 30) / 2 - monster level) / 1.5 % | CODE, GAME (together with the next line) |
| After a win: drop-only thing | 49 + (L - 30) / 2 - monster level %, with the SAME random number as the second thing: if the monster still has both, only the difference of the two chances is left for this one | CODE |
| 靈葫咒 | no roll: works when HP is below a quarter of the maximum | DATA |
One monster gives at most one thing after a win. A second thing that was stolen can no longer drop (unless the monster had more than one).

## Thrown status things
The 身法 difference decides. **Equal 身法: nothing happens at all** (the script tests only "less" and "more").
| Thing | thrower faster | equal | thrower slower |
|---|---|---|---|
| 忘魂花, 迷魂香, 醍醐香, 紫罌粟, 腹蛇涎, 屍腐肉, 纏魂絲 | 80 % | 0 | 40 % |
| 三屍蠱, 鶴頂紅, 孔雀膽, 血海棠, 斷腸草, 金蠶蠱, 無影毒, 食妖蟲, 碧血蠶, 綑仙繩, 蠱卵 | 80 % | 0 | 59 % ("more than 40" was written instead of "less than 40") |
| 幻蠱 | 90 % | 0 | 49 % (same slip) |
| 化屍水 (mark: the next plain blow kills) | 70 % | 0 | 30 % |
| 赤蠍粉, 毒龍砂, 蜂巢 | 70 %, speed does not matter | | |
DATA; 忘魂花 GAME. Some monsters are immune (黏怪 and some others to sleep and hold; 39 listed ones, mostly bosses, to the strong poisons and 化屍水): read, not tried.

### Strong poisons, 化屍水, 天罡戰氣, 隱蠱
- **化屍水 does not kill by itself.** If the throw works, the target is marked (status 97). The next plain blow on it, also a critical, kills. GAME: 3 of 3 marked targets died from one plain blow, all at full HP, two of them never hurt before. A damage spell on a marked target did only its own damage and the mark stayed (GAME, once). No earlier wound is needed: the throw worked on targets with full HP.
- **Only the normal attack command counts, and only one that hits a single target.** GAME: sword (also with 醉仙望月步 on, real cast, 2 of 2 kills), critical hits. **Weapons that hit everybody do not work**: 11 hits with 長鞭 on a marked monster, no kill, the mark stayed. The cause (DATA): these scripts aim at the whole side but ask about "the target", which is nobody then; 玄冥寶刀 in 阿奴's hand has the same slip (not tried). Spells, special moves, thrown things and poison damage do not count either.
- Another strong poison thrown afterwards clears the mark (DATA).
- **無影毒 = half of the target's maximum HP, at once** (DATA, GAME: 8000 → 4000, 800 → 400).
- **天罡戰氣 and 血海棠 each double 無影毒 to all of the HP.** GAME: 真羅剎鬼婆 fell from 8000 HP after a real cast of 天罡戰氣; with 血海棠 8000 instead of 4000.
- **鶴頂紅 halves the damage its victim deals** (GAME: about 660 -> 320). **血海棠 doubles the damage its victim takes.** Both can be on one monster. Their descriptions do not say so.
- **What 血海棠 and 天罡戰氣 double.** Both use the same list of kinds (CODE). They multiply: together x4.

| Damage | plain | 血海棠 | both |
|---|---|---|---|
| normal attack (last boss, same save) | 268-276 | 526-532 | 1032-1052 |
| 乾坤一擲 (fixed 2500, costs 5000 money) | 2500 | 5000 | **10000** |
| 無影毒 (half of maximum HP) | 4000 of 8000 | 8000 | **70000 shown** on the last boss (35000 HP) |
| thrown weapons (袖裡劍) | 170 | 340 | |
| spells without element (天劍) | 412-437 | 408-437 | not doubled |
| fist moves (一陽指) | 191-206 | 195-202 | not doubled |
| element spells (天雷破, 三昧真火) | 293-301, 191-200 | 290-299, 187-200 | not doubled |
| the poison's own loss each round | 40 or 80 | the same | not doubled |

All GAME, DVD version, HP and some values set in memory, 3 or more tries each. 天罡戰氣 stayed on for 7 rounds after the round it was cast, and stays on through death.
- **Throwing and "using" a strong poison are two different scripts** (DATA). The throw rolls the dice and asks the list of 39 monsters (almost every boss). The use script does neither: it always works. Normally only your own side can be chosen for use; the R glitch ([GLITCH_CAUSES.md](GLITCH_CAUSES.md)) turns it on the enemy. 化屍水 can only be thrown. If somebody of the party wears 五毒珠 the use script may stop (DATA, not tried).
- GAME, both on the list of 39: 血海棠 thrown at 毒神龍 and at 水魔拜月教主 did nothing; used through R it set the poison and the double damage on both. **無影毒 through R with 天罡戰氣 on killed 水魔拜月教主 from 35000 HP in one go.** Without the doubling it takes two.
- Most bosses are on a list of 39 monsters for which **thrown** strong poisons do nothing. 真羅剎鬼婆 is not on it (GAME). Full list: [STATUS_AND_SWITCHES.md](STATUS_AND_SWITCHES.md).
- **隱蠱**: 3 rounds without any enemy action (GAME). It fails with 「使用失敗！！」 only while fight switch 12 is on. Only the last boss, 水魔拜月教主, turns it on, but the same script turns it off again at once (GAME: on for about one frame), so it blocks nothing. **隱蠱 works in the last fight** (GAME, DVD version, started from a save just before it, 李逍遙, 趙靈兒 and 阿奴: 9 of 9, one of them with the boss at 8000 HP). The two scripts are the same in the Steam files; not played there.
- **靈心珠 and 「沒有效果！！」**: GAME, 小巫師 casting 咒封 for about 50 rounds: 林月如 with 靈心珠 was never sealed, and the message 「沒有效果！！」 came 10 times. 水魔拜月教主 has a move that leads to the same script (DATA, not seen in that fight).

### Poison plan for bosses
Every boss of a story fight that is on the list of 39, and 真羅剎鬼婆. Through R 無影毒 takes half of the maximum HP of any of them, all of it with 天罡戰氣 or 血海棠. GAME only for 毒神龍 and 水魔拜月教主; the rest follows from the scripts. A fight that the story ends in its own way (石長老 with 32767 HP, for example) was not tried. If 乾坤一擲 is the plan: HP / 10000 throws with both effects, so 4 for the last boss.
Supply: 煉蠱皿, one egg per step: 三屍蠱 + 雞蛋 = 鶴頂紅, + 雞蛋 = 孔雀膽, + 雞蛋 = 血海棠, + 雞蛋 = 斷腸草, + 雞蛋 = 金蠶蠱, + 雞蛋 = 無影毒 (DATA, by the calculator; either order).
The other way: + 十里香 goes one step down. 無影毒 -> 金蠶蠱 -> 斷腸草 -> 血海棠, three 十里香 (GAME, made several times).

| Boss | Number | HP | 身法 | Fight | Strong poison thrown |
|---|---|---|---|---|---|
| 羅剎鬼婆 | 667 | 4500 | 130 | 2801 | no effect |
| 狐狸精 | 267 | 1800 | 120 | 2808 | no effect |
| 蛇妖男 | 257 | 2200 | 80 | 2809 | no effect |
| 智修大師 | 317 | 1800 | 37 | 2812 | no effect |
| 殭屍王 | 447 | 5300 | 52 | 2813 | no effect |
| 赤鬼王 | 507 | 5700 | 52 | 2814 | no effect |
| 石長老 | 547 | 32767 | 108 | 2815, 2819 | no effect |
| 女飛賊 | 597 | 1600 | 225 | 2816, 2817, 2849 | no effect |
| 五毒金蟾 | 646 | 4200 | 61 | 2818 | no effect |
| 金蟾鬼母 | 658 | 2200 | 83 | 2818 | no effect |
| 林天南 | 677 | 10000 | 65 | 2820 | no effect |
| 蝶精彩依 | 687 | 2190 | 63 | 2821 | no effect |
| 人形毒娘子 | 1557 | 2400 | 70 | 2822 | no effect |
| 六腳蜘蛛 | 757 | 32767 | 63 | 2823 | no effect |
| 太師叔 | 887 | 3400 | 94 | 2824 | no effect |
| 天鬼皇 | 927 | 10000 | 68 | 2825 | no effect |
| 鎮獄明王 | 967 | 13723 | 91 | 2826 | no effect |
| 風神龍 | 977 | 7950 | 96 | 2827 | no effect |
| 土神龍 | 987 | 8550 | 101 | 2828 | no effect |
| 毒神龍 | 997 | 7350 | 94 | 2829 | no effect |
| 雷神龍 | 1007 | 8250 | 104 | 2830 | no effect |
| 冰神龍 | 1017 | 8250 | 96 | 2831 | no effect |
| 金神龍 | 1027 | 10000 | 106 | 2832 | no effect |
| 火神龍 | 1037 | 9350 | 96 | 2833 | no effect |
| 金翅鳳凰 | 1087 | 3300 | 106 | 2834 | no effect |
| 木道人 | 1157 | 7200 | 112 | 2835 | no effect |
| 火麒麟 | 1217 | 4900 | 112 | 2837 | no effect |
| 水魔獸 | 1227 | 8600 | 122 | 2839 | no effect |
| 真羅剎鬼婆 | 1607 | 8000 | 130 | 2840 | works |
| 林月如（強） | 1537 | 5500 | 125 | 2841 | no effect |
| 蓋羅嬌 | 1307 | 7500 | 172 | 2842 | no effect |
| 牛鬼（地魔獸） | 1397 | 5570 | 140 | 2843 | no effect |
| 巫王侍衛 | 1496 | 5550 | 173 | 2844 | no effect |
| 巫王侍衛 | 1498 | 5550 | 173 | 2844 | no effect |
| 樹妖 | 1517 | 14180 | 152 | 2845 | no effect |
| 拜月教主 | 1527 | 30000 | 154 | 2846 | no effect |
| 水魔拜月教主 | 1547 | 35000 | 160 | 2847 | no effect |
| 石長老 | 1567 | 9000 | 108 | 2848 | no effect |
| 小女飛賊 | 1577 | 32767 | 222 | 2850 | no effect |
| 月如飛賊裝 | 1587 | 5600 | 222 | 2851 | no effect |

## Status spells
One try only: each of these scripts ends after its first roll.
| Spell | Chance | Basis |
|---|---|---|
| 迴夢 (sleep) | 身法 difference above 30: 70 %; exactly 30: 0; below 30, also when slower: 40 % | DATA |
| 鬼降 (madness) | above 30: 80 %; exactly 30: 0; below 30, also when slower: 60 % | DATA |
| 三屍咒 | above 30: 90 %; exactly 30: 0; below 30: 70 % | DATA |
| Waking by a blow | the end of each blow script rolls for it: 9 % for a plain blow, 29 or 49 % for many stronger ones | DATA, agrees with the GAME |
| 奪魂 (kills), by LEVEL difference | above 10: 50 %; exactly 10: 0; 5-9: 30 %; 0-4: 15 %; lower level: 5 % | DATA |
| 萬蠱蝕天, 御蜂術 | poison 70 % | DATA |
| 萬蟻蝕象 | poison 80 % | DATA |

## Hidden training
Every order adds one to a hidden counter of the hero. From a certain count on, each further order rolls for a gain; a gain sets the counter back to 0 and is added after a WON fight (not for a fallen hero). What happens to it after fleeing is not known. Only one gain per number and fight.
| Order | Counter |
|---|---|
| 攻擊 | 60 % max HP, 40 % 武術 |
| a spell that costs MP | max MP |
| 防禦 | 防禦 |
| fleeing (a try that fails) | 60 % 身法, 40 % 吉運 |
| nothing | 靈力 is never trained: its rules exist, but nothing calls them |

Chance for +1 / +2 / +3 at a count of:
| | first step | second step | last step |
|---|---|---|---|
| max HP, max MP | 15-17: 50 / 0 / 0 | 18-20: 20 / 40 / 0 | 21 on: 20 / 50 / 30 |
| 武術 | 15-17: 60 / 0 / 0 | 18-20: 40 / 30 / 0 | 21 on: 30 / 50 / 20 |
| 防禦 | 12-14: 50 / 0 / 0 | 15-17: 20 / 40 / 0 | 18 on: 30 / 50 / 20 |
| 身法 | 10-12: 40 / 0 / 0 | 13-15: 40 / 30 / 0 | 16 on: 30 / 70 / 0 |
| 吉運 | 10-12: 50 / 0 / 0 | 13-15: 40 / 30 / 0 | 16 on: 30 / 70 / 0 |
CODE; counting and one gain seen in the GAME.

## Level up
武術, 靈力, 防禦, 身法, 吉運: the table value -1, 0 or +1, a third each; max HP and MP: a slightly wider spread. Then each is forced into fixed limits (CODE): HP 10-15, MP 7-17, 武術 4-5, 靈力 always 4, 防禦 2-3, 身法 2-3, 吉運 10-15 (the table says 2, so it is mostly 10). GAME: 6 level-ups all inside; table changed to HP 100 and 武術 50 gave +15 and +5.

## 煉蠱皿: no dice, but the order counts
30 pairs give something else when the two things are put in the other way round; besides these a 蠱卵 put in first always gives its own result. The cause: when both stand on the same step, and for MP food (鼠兒果 ... 靈蠱) with mixed food (雞蛋 ... 糖葫蘆), the thing put in FIRST decides the step.
Useful: put the food first. 雞蛋 + 鼠兒果 / 還神丹 / 龍涎草 / 靈山仙芝 / 雪蓮子 / 靈蠱 goes one step up each time, to 天仙玉露, for one egg per step; the other way round nothing is gained.
GAME (both orders tried): 雞蛋 with 還神丹 and 靈蠱. One order tried: 還神丹 + 茶葉蛋, 還神丹 + 酒, 茶葉蛋 + 靈蠱, 酒 + 靈蠱, 銀杏子 + 還神丹. All as listed.
| a, b | a first | b first |
|---|---|---|
| 冰蠶蠱, 鹽巴 | 火蠶蠱 | 冰蠶蠱 |
| 碧血蠶, 九陰散 | 醍醐香 | 迷魂香 |
| 醍醐香, 毒龍膽 | 迷魂香 | 蜂巢 |
| 八仙石, 靈蠱 | 靈蠱 | 天仙玉露 |
| 銀杏子, 還神丹 | 龍涎草 | 還神丹 |
| 銀杏子, 茶葉蛋 | 酒 | 茶葉蛋 |
| 銀杏子, 醃肉 | 行軍丹 | 醃肉 |
| 玉菩提, 糖葫蘆 | 燒肉 | 糖葫蘆 |
| 試煉果, 酒 | 水果 | 酒 |
| 舍利子, 水果 | 糖葫蘆 | 水果 |
| 鼠兒果, 雞蛋 | 鼠兒果 | 還神丹 |
| 還神丹, 雞蛋 | 還神丹 | 龍涎草 |
| 還神丹, 茶葉蛋 | 還神丹 | 龍涎草 |
| 還神丹, 酒 | 龍涎草 | 靈山仙芝 |
| 龍涎草, 雞蛋 | 龍涎草 | 靈山仙芝 |
| 龍涎草, 茶葉蛋 | 龍涎草 | 靈山仙芝 |
| 靈山仙芝, 雞蛋 | 靈山仙芝 | 雪蓮子 |
| 靈山仙芝, 茶葉蛋 | 靈山仙芝 | 雪蓮子 |
| 靈山仙芝, 酒 | 靈山仙芝 | 雪蓮子 |
| 雪蓮子, 雞蛋 | 雪蓮子 | 靈蠱 |
| 雪蓮子, 茶葉蛋 | 雪蓮子 | 靈蠱 |
| 雪蓮子, 酒 | 雪蓮子 | 靈蠱 |
| 雪蓮子, 水果 | 雪蓮子 | 靈蠱 |
| 靈蠱, 雞蛋 | 靈蠱 | 天仙玉露 |
| 靈蠱, 茶葉蛋 | 靈蠱 | 天仙玉露 |
| 靈蠱, 酒 | 靈蠱 | 天仙玉露 |
| 靈蠱, 水果 | 靈蠱 | 天仙玉露 |
| 靈蠱, 糖葫蘆 | 靈蠱 | 天仙玉露 |
| 糖葫蘆, 金創藥 | 金創藥 | 蟠果 |
| 燒肉, 蟠果 | 蟠果 | 紫菁玉蓉膏 |
The table of the chiuinan page: 1,608 cells right in both orders, 29 right in one order only, 23 different in both. Of these 23, 九陰散 + 火蠶蠱 (醍醐香), 毒龍膽 + 食妖蟲 and 毒龍膽 + 碧血蠶 (迷魂香) were tried: these rules are right for the DVD version.

## The dice themselves
One generator for everything (also for pictures such as rain), started from the clock when the game starts. Loading a save does not reset it, so the same fight after loading goes differently. CODE.

## Checks in the running copy
Numbers of the heroes were written into memory (speed, full HP and MP, 60 of the thing); the dice were not touched.
- Critical rolls: 38 of 262 blows = 14.5 % (rule: 15 %).
- 忘魂花 with equal 身法: 0 of 28.
- 1 faster: 14 of 16 (rule 80 %). Measured one round later, after two blows: 17 of 28, because blows wake the sleeper.
- 1 slower: 2 of 14 (rule 40 %); later rounds at 1, 5 and 20 slower: 17 of 36. Together 19 of 50 = 38 %.
- Woken by two blows: 2 of 16 (rule about 17 %).
- Training: blows count up HP and 武術 about 2 : 1; one +1 max HP was noted at count 15 (waiting for the end of the fight; adding it was not seen), and the counter went back to 0. The counters stay from round to round.
- Blows (2027-01-01, 112, lv 10/9): whip 29, 24, 27 (formula 27-28 +-5); sword critical 144 (2 x 70); monster 237 on 李逍遙 24 (formula 24).
- Theft from an untouched 五毒巨蛇, 李逍遙 吉運 122, snake 身法 35: 6 of 6 snakes lost their 火蠶蠱 with the first theft (5 more fights before that look the same, counter was not exact).
- Drops after a win: the rule fits (2027-01-02). First test, 36 of 76 against about 45, was wrong: monsters were set to 1 HP, and a monster with few HP may flee (number 101), which drops nothing. Snakes 194-198 flee at 20 %, 204-208 at 10 %. With fleeing off (number 101 = -1; 0 is not enough, 1 HP of 210 counts as 0 %): **27 of 52, rule 30.8 +- 3.5**. Together with a run at limit 0: 43 of 81, rule 47.3 +- 4.4. Still a little low, within chance.

## Not tested in the game
All rows without GAME. The sleep spells, 奪魂, guarding and covering are only read.
