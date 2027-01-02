# What decides the moves of monsters

[Index](README.md) | [繁體中文](../zh-TW/MONSTER_MOVES.md)

Every monster has its own turn script: number 180 in gmon.dat is the script, and the game runs it when the monster's turn comes (CODE). This table is made from the files (DATA); the rows were not checked one by one in the game.

How to read it:
- The game asks the conditions **from left to right** and takes the first that fits. "else" is what remains.
- "40 %" is a random number 0-99, new for every action.
- The number after an element is the power; the formula is in [CHANCES.md](CHANCES.md). Things joined with "+" belong to one move and do not always all happen.
- "HP below" means the present HP of the monster.
- "Again" is number 107: the chance in % to act one more time in the same round (CODE).
- Confused, sleeping or held monsters do not follow this table.

| Monster | No. | Script | Again % | Moves |
|---|---|---|---|---|
| 綠葉小妖 | 14 | 820 | - | plain blow |
| 綠葉妖精 | 24 | 821 | - | round 1: wind 6; else: plain blow 80 %, wind 6 20 % |
| 黏怪 | 54 | 824 | - | plain blow |
| 蛇女靈兒 | 184 | 837 | - | other (script 837) |
| 蜜蜂 | 34 | 822 | - | plain blow + poison |
| 蛹 | 44 | 823 | - | plain blow |
| 燈籠小妖 | 64 | 825 | - | plain blow |
| 黑毛小妖 | 74 | 826 | - | plain blow |
| 酒甕小妖 | 84 | 827 | - | plain blow |
| 苗人拳 | 94 | 828 | - | plain blow |
| 小雙鉤 | 144 | 833 | - | plain blow |
| 暗器手 | 154 | 834 | - | special attack 9 |
| 錘護院 | 164 | 835 | - | plain blow |
| 赤黏怪 | 214 | 840 | 50 | HP below 60: 〔calls 赤黏怪 + takes 20 HP 70 %, plain blow 30 %〕; else: plain blow |
| 胖苗人 | 104 | 829 | 50 | HP below 70: 〔special attack 9 40 %, heals 75 60 %〕; HP below 160: 〔plain blow 35 %, special attack 9 45 %, heals 75 20 %〕; else: plain blow 70 %, special attack 9 30 % |
| 羅漢腿 | 124 | 831 | 60 | plain blow |
| 刀手 | 134 | 832 | - | plain blow 60 %, special attack 12 40 % |
| 綠色小蛇 | 194 | 838 | - | plain blow |
| 赤色小蛇 | 204 | 839 | - | plain blow |
| 林月如（鞭） | 114 | 830 | 75 | HP below 0 (HP of another): 〔HP below 60: heavy blow (x2); else: plain blow 80 %, heavy blow (x2) 20 %〕; HP below 60: heavy blow (x2); else: plain blow 70 %, heavy blow (x2) 30 % |
| 林月如（劍） | 174 | 836 | 50 | HP below 0 (HP of another): 〔plain blow 75 %, special attack 11 25 %〕; else: plain blow 75 %, special attack 11 25 % |
| 五毒巨蛇 | 224 | 841 | - | HP below 130: 〔plain blow 10 %, poison 11 + poison 90 %〕; else: plain blow 70 %, poison 11 + poison 30 % |
| 大壁虎 | 234 | 842 | - | plain blow |
| 九頭蛇 | 244 | 843 | - | plain blow 70 %, fire 14 30 % |
| 智修大師 | 314 | 850 | - | special script, contains: special attack 20 + heals 220 |
| 蛇妖男 | 254 | 844 | 50 | switch 14 is 0: special attack 10; HP below 220: 〔heals 75 80 %, special attack 10 20 %〕; HP below 660: 〔plain blow 40 %, special attack 10 30 %, heals 75 30 %〕; HP below 1320: 〔plain blow 55 %, special attack 10 45 %〕; else: plain blow 55 %, special attack 10 45 % |
| 狐狸精 | 264 | 845 | 70 | round 1 and every 9 rounds after: calls 蜜蜂 + plain blow; HP below 180: 〔thunder 12 50 %, sleep 20 %, heals 220 30 %〕; HP below 360: 〔plain blow 10 %, thunder 12 50 %, sleep 10 %, heals 220 30 %〕; HP below 720: 〔plain blow 10 %, thunder 12 50 %, sleep 30 %, heals 220 10 %〕; else: plain blow 40 %, thunder 12 30 %, sleep 30 % |
| 老虎 | 274 | 846 | - | plain blow 75 %, heavy blow (x2) 25 % |
| 智杖和尚 | 284 | 847 | - | plain blow |
| 紅衣喇嘛 | 294 | 848 | - | plain blow |
| 灰衣喇嘛 | 304 | 849 | - | plain blow |
| 黃衣刀僧 | 324 | 851 | - | plain blow |
| 殭屍 | 334 | 852 | - | plain blow + poison |
| 飛頭 | 354 | 854 | - | plain blow |
| 開膛鬼 | 364 | 855 | - | plain blow + poison |
| 菜刀婆婆 | 344 | 853 | - | special script, contains: plain blow |
| 殭屍兵B | 384 | 857 | - | plain blow |
| 殭屍兵C | 404 | 859 | - | plain blow |
| 殭屍兵A | 414 | 860 | - | plain blow |
| 白無常 | 394 | 858 | - | plain blow 60 %, HP to 0 40 % |
| 半截殭屍 | 374 | 856 | - | plain blow 60 %, confusion 40 % |
| 伏地羅漢 | 424 | 861 | - | plain blow 40 %, wind 8 60 % |
| 殭屍王 | 444 | 863 | - | earth 22 40 %, poison 15 + poison 30 %, confusion 30 % |
| 青鬼 | 454 | 864 | - | plain blow 70 %, water 15 30 % |
| 紅鬼 | 464 | 865 | - | HP below 150: heals 75; HP below 200: 〔heals 75 80 %, fire 16 20 %〕; else: plain blow 60 %, fire 16 40 % |
| 血雲霧 | 474 | 866 | 50 | round 7: calls 血雲霧 + plain blow; HP below 300: 〔plain blow 20 %, calls 血雲霧 + plain blow 30 %, heals 220 50 %〕; HP below 600: 〔plain blow 50 %, calls 血雲霧 + plain blow 10 %, heals 220 40 %〕; else: plain blow |
| 連體妖 | 484 | 867 | - | confusion |
| 赤鬼王 | 504 | 869 | - | HP below 1040: 〔earth 13 20 %, special attack 20 50 %, HP to 0 30 %〕; else: plain blow 30 %, fire 10 20 %, earth 13 20 %, special attack 20 10 %, HP to 0 20 % |
| 小土鬼 | 564 | 875 | - | HP below 150: 〔calls 肥肥 60 %, fire 15 40 %〕; round 5: calls 肥肥; else: plain blow 60 %, fire 15 40 % |
| 血口蟲 | 494 | 868 | - | plain blow |
| 苗槍族 | 514 | 870 | 50 | plain blow |
| 劍護院 | 524 | 871 | - | plain blow |
| 槍卒 | 534 | 872 | 50 | plain blow |
| 黑衣女賊 | 584 | 877 | - | special attack 10 |
| 赤蜈蚣 | 604 | 879 | - | plain blow 70 %, poison 17 + poison 30 % |
| 小毒蠍 | 614 | 880 | - | plain blow + poison |
| 紅食火蟾 | 634 | 882 | - | fire 8 50 %, fire 11 30 %, fire 14 20 % |
| 掃把妖 | 434 | 862 | - | round 1 and every 3 rounds after: calls 掃把妖 + plain blow; else: plain blow |
| 綠食火蟾 | 554 | 874 | - | HP below 40: 〔special attack 7 60 %, heals 75 40 %〕; else: special attack 7 |
| 藍食火蟾 | 624 | 881 | - | water 8 70 %, water 13 30 % |
| 金蟾鬼母 | 654 | 884 | - | HP below 420 (HP of another): heals 220; HP below 840 (HP of another): 〔special attack 9 + plain blow 10 %, spells sealed 10 %, poison 15 + poison + poison 13 20 %, heals 220 60 %〕; HP below 220: 〔poison 15 + poison + poison 13 20 %, heals 220 80 %〕; HP below 440: 〔spells sealed 10 %, poison 15 + poison + poison 13 30 %, heals 220 60 %〕; else: special attack 9 + plain blow 20 %, spells sealed 30 %, confusion 20 %, poison 15 + poison + poison 13 30 % |
| 女飛賊 | 594 | 878 | - | HP below 330: 〔〔special attack 14 + special attack 10 70 %, special attack 10 + special attack 14 30 %〕 30 %, fire 20 70 %〕; else: 〔special attack 14 + special attack 10 70 %, special attack 10 + special attack 14 30 %〕 60 %, fire 20 40 % |
| 五毒金蟾 | 644 | 883 | - | poison 19 + poison + poison 14 |
| 五彩蜘蛛 | 734 | 892 | - | plain blow + poison |
| 黑蜘蛛精 | 744 | 893 | - | plain blow + poison 60 %, thunder 20 40 % |
| 蝶精彩依 | 684 | 887 | - | round 1: leaves the fight; round 2: leaves the fight; round 3: water 20; round 7: other (script 1337); HP below 1000: 〔water 20 30 %, heals 800 70 %〕; else: water 20 |
| 六腳蜘蛛 | 754 | 894 | - | round 1: plain blow; round 2: thunder 22; round 3: thunder 28; round 4: thunder 22; round 5: thunder 22; round 6: thunder 36; round 7: thunder 36; round 8: thunder 36; round 9: thunder 36 |
| 林天南 | 674 | 886 | - | round 1: plain blow; round 2: plain blow; round 3: special attack 18; round 4: special attack 23 + takes 20 HP; round 5: special attack 13; round 6: special attack 28 |
| 天鬼皇 | 924 | 911 | - | round 1: special attack 30; switch 11 is 0: special attack 28; HP below 3000: 〔fire 20 60 %, thunder 24 20 %, special attack 33 20 %〕; else: fire 20 10 %, special attack 28 30 %, thunder 24 30 %, special attack 33 20 %, special attack 30 10 % |
| 肥肥 | 574 | 876 | 50 | special attack 17 |
| 怪老頭 | 864 | 905 | - | confusion |
| 小雷公 | 784 | 897 | - | thunder 10 40 %, thunder 15 60 % |
| 公揹婆 | 834 | 902 | 50 | HP below 130: heals 75; else: plain blow |
| 鐵叉牛頭 | 894 | 908 | - | plain blow |
| 土蛟龍 | 904 | 909 | - | HP below 290: 〔earth 27 30 %, heals 220 70 %〕; else: plain blow 50 %, earth 27 50 % |
| 刑天 | 914 | 910 | - | round 1: special attack 20 + takes 20 HP; else: plain blow 60 %, special attack 20 + takes 20 HP 40 % |
| 毒蚤 | 694 | 888 | - | plain blow + poison |
| 哈將 | 774 | 896 | - | plain blow 60 %, wind 11 40 % |
| 巨斧武士 | 794 | 898 | - | plain blow |
| 豬頭獸人 | 824 | 901 | - | plain blow |
| 金鎚武士 | 804 | 899 | - | plain blow |
| 角力士 | 814 | 900 | - | plain blow |
| 蜘蛛 | 714 | 890 | - | plain blow + poison |
| 笑影 | 724 | 891 | - | plain blow 80 %, leaves the fight + special attack 38 + plain blow 20 % |
| 醉羅漢 | 764 | 895 | - | HP below 118: 〔special attack 13 + sleep 30 %, heals 220 70 %〕; else: special attack 13 + sleep |
| 哭影 | 854 | 904 | - | plain blow 80 %, leaves the fight + special attack 38 + plain blow 20 % |
| 鐮刀鼬 | 934 | 912 | 50 | plain blow 50 %, special attack 17 50 % |
| 小女飛賊 | 1574 | 1430 | - | round 1: other (script 1880); round 2: other (script 1881); round 3: heals 5; round 4: other (script 1883); round 5: heals 5; round 6: other (script 1885); round 7: other (script 1886); round 8: other (script 1887); round 9: heals 5; round 10: other (script 1888); round 11: other (script 1889) |
| 枯樹精 | 704 | 889 | - | special attack 8 |
| 跳跳蛙 | 954 | 914 | - | round 1 and every 3 rounds after: calls 跳跳蛙 + plain blow; else: plain blow |
| 鎮獄明王 | 964 | 915 | - | round 1: special attack 38; HP below 4500: 〔thunder 32 30 %, special attack 34 30 %, fire 30 20 %, water 30 20 %〕; HP below 9000: 〔special attack 38 10 %, thunder 32 10 %, special attack 34 10 %, fire 30 20 %, earth 31 20 %, thunder 25 10 %, water 30 20 %〕; else: special attack 38 30 %, special attack 34 10 %, fire 30 20 %, earth 31 20 %, thunder 25 20 % |
| 紫獸人 | 874 | 906 | - | plain blow 30 %, special attack 19 70 % |
| 太師叔 | 884 | 907 | - | HP below 1000: 〔special attack 32 40 %, special attack 18 30 %, special attack 23 30 %〕; else: special attack 27 40 %, special attack 32 10 %, special attack 18 30 %, special attack 23 20 % |
| 芒刺鬼 | 944 | 913 | - | plain blow 60 %, special attack 25 40 % |
| 毒神龍 | 994 | 918 | - | round 1: poison 36 + poison; else: plain blow 30 %, poison 28 + HP to 0 + poison 20 %, poison 36 + poison 50 % |
| 紫鳳鳥 | 1064 | 925 | - | plain blow |
| 草頭小妖 | 1134 | 932 | - | round 7: calls 牡丹精; HP below 250: calls 牡丹精; else: plain blow |
| 小狐狸精 | 1594 | 1843 | 10 | plain blow 30 %, thunder 12 50 %, sleep 20 % |
| 大手 | 844 | 903 | - | plain blow |
| 風神龍 | 974 | 916 | - | round 1: wind 43; else: plain blow 25 %, wind 43 75 % |
| 冰神龍 | 1014 | 920 | - | round 1: water 40; HP below 825: water 40; else: plain blow 25 %, water 40 75 % |
| 火神龍 | 1034 | 922 | - | round 1: fire 41; HP below 935: fire 41; else: plain blow 20 %, special attack 34 60 %, fire 41 20 % |
| 狒狒 | 1044 | 923 | - | plain blow |
| 猩猩 | 1054 | 924 | - | HP below 180: other (script 1361); HP below 360: plain blow; else: plain blow |
| 鳥人 | 1074 | 926 | - | plain blow 50 %, thunder 12 50 % |
| 毒菇小妖 | 1124 | 931 | - | plain blow + poison |
| 黑衣道眾 | 1114 | 930 | - | HP below 1000 (HP of another): heals 75; HP below 500: 〔spells sealed 50 %, wind 11 30 %, heals 75 20 %〕; HP below 1000: 〔spells sealed 50 %, wind 11 40 %, heals 75 10 %〕; round 1: spells sealed; else: spells sealed 60 %, wind 11 40 % |
| 樹根 | 1174 | 936 | - | plain blow |
| 人形毒娘子 | 1554 | 974 | - | round 1: poison 22 + poison; HP below 18000: 〔thunder 14 10 %, thunder 20 35 %, thunder 28 35 %, poison 22 + poison 20 %〕; HP below 27000: 〔thunder 14 20 %, thunder 20 25 %, thunder 28 25 %, poison 22 + poison 30 %〕; else: thunder 14 30 %, thunder 20 20 %, thunder 28 20 %, poison 22 + poison 30 % |
| 土神龍 | 984 | 917 | - | round 1: earth 37; HP below 855: 〔earth 37 30 %, heals 220 70 %〕; HP below 1710: 〔plain blow 20 %, earth 37 40 %, heals 220 40 %〕; else: plain blow 50 %, earth 37 50 % |
| 牡丹精 | 1144 | 933 | - | HP below 500: 〔heals 220 30 %, plain blow 30 %, wind 18 40 %〕; else: plain blow 55 %, wind 18 45 % |
| 小獨角 | 1184 | 937 | - | plain blow 75 %, sleep 25 % |
| 雷神龍 | 1004 | 919 | - | round 1: thunder 42; HP below 825: thunder 42; else: plain blow 25 %, thunder 42 75 % |
| 半人樹妖 | 1104 | 929 | - | plain blow 30 %, sleep 70 % |
| 金神龍 | 1024 | 921 | - | round 1: special attack 43; round 2: special attack 43; round 3: special attack 43; HP below 1000: 〔special attack 43 20 %, heals 220 80 %〕; HP below 2000: 〔special attack 43 40 %, heals 220 60 %〕; else: plain blow 60 %, special attack 43 40 % |
| 金翅鳳凰 | 1084 | 927 | - | round 1: wind 42; HP below 330: 〔wind 42 30 %, heals 700 70 %〕; HP below 660: 〔wind 42 60 %, heals 700 40 %〕; HP below 1650: 〔plain blow 40 %, wind 42 40 %, heals 700 20 %〕; else: plain blow 60 %, wind 42 40 % |
| 尖頭樹妖 | 1094 | 928 | - | plain blow |
| 雷龍 | 1204 | 939 | - | HP below 500: 〔plain blow 35 %, earth 27 65 %〕; else: plain blow 45 %, earth 27 55 % |
| 石長老 | 544 | 873 | - | switch 10 is 1: 〔special attack 36 50 %, fire 32 50 %〕; round 1: fire 32; round 2: fire 32; round 3: special attack 36; round 4: special attack 36; round 5: special attack 36; round 6: fire 32; round 7: takes 2800 HP |
| 石長老 | 1564 | 873 | - | switch 10 is 1: 〔special attack 36 50 %, fire 32 50 %〕; round 1: fire 32; round 2: fire 32; round 3: special attack 36; round 4: special attack 36; round 5: special attack 36; round 6: fire 32; round 7: takes 2800 HP |
| 食人魚 | 1234 | 942 | - | plain blow |
| 大蝌蚪 | 1244 | 943 | - | plain blow |
| 蚌殼妖 | 1274 | 946 | - | plain blow 70 %, sleep 30 % |
| 羅剎鬼婆 | 664 | 885 | 100 | plain blow + poison + wind 22 + confusion + special attack 47 + fire 42 + earth 45 |
| 木道人 | 1154 | 934 | - | switch -7 is 1: special attack 45; round 1 and every 6 rounds after: calls 黑衣道眾 + plain blow; else: sleep 15 %, special attack 33 15 %, wind 25 15 %, thunder 32 15 %, thunder 38 15 %, water 42 15 %, special attack 45 10 % |
| 火蛟龍 | 1194 | 938 | - | round 1: fire 23; HP below 450: fire 23; else: plain blow 30 %, fire 23 70 % |
| 火麒麟 | 1214 | 940 | - | switch -7 is 1: fire 26; HP below 1000: 〔fire 35 25 %, fire 42 25 %, fire 26 20 %, heals 700 30 %〕; HP below 2000: 〔fire 35 20 %, fire 42 30 %, fire 26 25 %, heals 700 25 %〕; HP below 3000: 〔fire 35 20 %, fire 42 25 %, fire 26 35 %, heals 700 20 %〕; else: fire 35 20 %, fire 42 40 %, fire 26 40 % |
| 短腿章魚 | 1284 | 947 | - | plain blow |
| 林月如（強） | 1534 | 972 | 40 | round 1: wind 32; HP below 1650: 〔special attack 18 10 %, special attack 24 0 %, special attack 32 30 %, plain blow 5 %, heavy blow (x2) 10 %, wind 32 45 %〕; else: plain blow 20 %, special attack 18 10 %, special attack 24 10 %, special attack 32 20 %, heavy blow (x2) 10 %, wind 32 30 % |
| 真羅剎鬼婆 | 1604 | 1846 | 25 | round 1 and every 6 rounds after: calls 笑影 + plain blow + calls 哭影; HP below 1500: 〔special attack 47 30 %, fire 42 30 %, earth 45 20 %, wind 13 + confusion 20 %〕; HP below 3000: 〔plain blow 15 %, plain blow + poison 15 %, earth 45 35 %, wind 13 + confusion 35 %〕; else: plain blow 40 %, plain blow + poison 40 %, wind 13 + confusion 20 % |
| 苗人拳1 | 1374 | 956 | 100 | plain blow |
| 傻仔龜 | 1254 | 944 | - | HP below 500: calls 雷蛟龍; else: plain blow |
| 海螺女 | 1294 | 948 | - | HP below 800: 〔plain blow 5 %, wind 22 95 %〕; HP below 1600: 〔plain blow 65 %, wind 22 35 %〕; else: plain blow 90 %, wind 22 10 % |
| 紫九頭蛇 | 1334 | 952 | - | HP below 1250: 〔plain blow 80 %, water 34 20 %〕; else: plain blow 90 %, water 34 10 % |
| 水魔獸 | 1224 | 941 | - | switch -7 is 1: earth 37; first 1 rounds: poison 28 + poison; round 1 and every 7 rounds after: poison 28 + poison; else: plain blow 40 %, earth 37 35 %, poison 28 + poison 10 %, water 36 15 % |
| 蓋羅嬌 | 1304 | 949 | - | HP below 900: heals 300; HP below 2200: 〔plain blow 5 %, spells sealed 20 %, poison 22 + poison 20 %, water 26 25 %, heals 300 30 %〕; HP below 4300: 〔plain blow 25 %, spells sealed 20 %, poison 22 + poison 20 %, water 26 20 %, heals 300 15 %〕; else: plain blow 35 %, spells sealed 25 %, poison 22 + poison 25 %, water 26 15 % |
| 土蜘蛛 | 1324 | 951 | - | HP below 1100: 〔plain blow 70 %, earth 28 30 %〕; else: plain blow 90 %, earth 28 10 % |
| 苗槍族1 | 1354 | 954 | 30 | plain blow |
| 長鞭苗女 | 1364 | 955 | 100 | HP below 600: 〔plain blow 33 %, heals 220 67 %〕; HP below 1000: 〔plain blow 20 %, heals 220 80 %〕; else: plain blow |
| 小苗女 | 1384 | 957 | - | plain blow |
| 尖嘴魔兵 | 1404 | 959 | - | earth 31 |
| 月如飛賊裝 | 1584 | 1460 | 50 | special attack 16 35 %, special attack 22 35 %, special attack 32 30 % |
| 五毒巨蠍 | 1314 | 950 | - | HP below 1100: 〔plain blow 30 %, poison 20 70 %〕; else: plain blow 60 %, poison 20 40 % |
| 青獸人 | 1434 | 962 | - | HP below 800: 〔fire 25 90 %, fire 34 10 %〕; HP below 1600: 〔fire 25 30 %, fire 34 70 %〕; else: fire 25 50 %, fire 34 50 % |
| 五毒蜈蚣 | 1344 | 953 | - | HP below 1000: 〔plain blow + poison 30 %, poison 22 + poison 70 %〕; else: plain blow + poison 60 %, poison 22 + poison 40 % |
| 食人獸 | 1424 | 961 | 100 | plain blow |
| 魔獸武士 | 1464 | 965 | - | from round 8: 〔plain blow 70 %, special attack 30 30 %〕; else: plain blow 80 %, special attack 30 20 % |
| 雙節棍苗 | 1164 | 935 | - | round 1: special attack 25 + takes 20 HP; HP below 200 (HP of another): special attack 25 + takes 20 HP; HP below 1000: 〔plain blow 15 %, special attack 25 + takes 20 HP 85 %〕; else: plain blow 75 %, special attack 25 + takes 20 HP 25 % |
| 鐵棍魔兵 | 1444 | 963 | - | HP below 1000: 〔plain blow 15 %, special attack 30 85 %〕; HP below 1600: 〔plain blow 50 %, special attack 30 50 %〕; else: plain blow 70 %, special attack 30 30 % |
| 雷蛟龍 | 1264 | 945 | - | switch -7 is 1: thunder 22; HP below 1200: 〔plain blow 45 %, thunder 22 40 %, heals 220 15 %〕; else: plain blow 70 %, thunder 22 30 % |
| 小巫師 | 1484 | 967 | - | HP below 1000: 〔plain blow 40 %, spells sealed 40 %, heals 220 20 %〕; else: plain blow 50 %, spells sealed 50 % |
| 黑苗祭司 | 1504 | 969 | - | plain blow + sleep + confusion + HP to 0 + heals 220 |
| 牛鬼（地魔獸） | 1394 | 958 | - | round 1: special attack 45 + takes 20 HP; else: plain blow 35 %, special attack 45 + takes 20 HP 65 % |
| 巫王侍衛 | 1494 | 968 | - | HP below 1000: 〔special attack 17 10 %, fire 43 90 %〕; HP below 2000: 〔special attack 17 50 %, fire 43 50 %〕; else: special attack 17 65 %, fire 43 35 % |
| 玩蛇女 | 1454 | 964 | - | HP below 2000: 〔plain blow + HP to 0 + poison 55 %, water 36 45 %〕; HP below 4000: 〔plain blow + HP to 0 + poison 70 %, water 36 30 %〕; else: plain blow + HP to 0 + poison 85 %, water 36 15 % |
| 瘟神 | 1414 | 960 | - | round 1: poison 33 + poison; else: plain blow + HP to 0 + poison 50 %, poison 33 + poison 50 % |
| 黑巫師 | 1474 | 966 | - | HP below 1000: 〔plain blow 10 %, special attack 27 15 %, thunder 32 20 %, thunder 41 35 %, calls 五毒蜈蚣 + plain blow 10 %, heals 500 10 %〕; HP below 1500: 〔plain blow 15 %, special attack 27 20 %, thunder 32 15 %, thunder 41 20 %, calls 五毒蜈蚣 + plain blow 20 %, heals 500 10 %〕; else: plain blow 25 %, special attack 27 20 %, thunder 32 20 %, thunder 41 20 %, calls 五毒蜈蚣 + plain blow 15 % |
| 樹妖 | 1514 | 970 | 100 | plain blow 30 %, poison 38 + poison 70 % |
| 拜月教主 | 1524 | 971 | 100 | round 1: spells sealed; round 2: 〔calls 小巫師 + plain blow 50 %, calls 尖嘴魔兵 + plain blow 50 %〕; round 3: poison 24 + poison; round 1 and every 9 rounds after: 〔calls 小巫師 + plain blow 50 %, calls 尖嘴魔兵 + plain blow 50 %〕; round 1 and every 7 rounds after: poison 24 + poison; round 1 and every 5 rounds after: spells sealed; HP below 1800: heals 300; HP below 10000: 〔poison 26 10 %, poison 32 10 %, poison 34 10 %, earth 33 10 %, fire 40 10 %, wind 30 10 %, water 40 10 %, thunder 41 10 %, earth 31 10 %, heals 300 10 %〕; HP below 20000: 〔poison 26 10 %, poison 32 10 %, poison 34 10 %, earth 33 10 %, fire 40 10 %, wind 30 10 %, water 40 10 %, thunder 41 15 %, earth 31 15 %〕; HP below 30000: 〔round 1 and every 5 rounds after: spells sealed; round 1 and every 7 rounds after: poison 24 + poison; round 1 and every 9 rounds after: 〔calls 小巫師 + plain blow 50 %, calls 尖嘴魔兵 + plain blow 50 %〕; round 1 and every 19 rounds after: heals 300; else: special attack 22 10 %, special attack 28 5 %, poison 26 10 %, poison 32 10 %, poison 34 10 %, earth 33 10 %, fire 37 5 %, fire 40 10 %, wind 30 10 %, water 40 5 %, thunder 28 5 %, thunder 41 5 %, earth 31 5 %〕; else: special attack 22 10 %, special attack 28 5 %, poison 26 10 %, poison 32 10 %, poison 34 10 %, earth 33 10 %, fire 37 5 %, fire 40 10 %, wind 30 10 %, water 40 5 %, thunder 28 5 %, thunder 41 5 %, earth 31 5 % |
| 水魔拜月教主 | 1544 | 973 | 100 | switch 13 is 0: poison 28 + poison; switch 12 is 0: other (script 1872); round 1: poison 28 + poison; HP below 9000: 〔earth 32 20 %, poison 28 + poison 10 %, water 42 15 %, poison 28 15 %, earth 35 5 %, wind 30 10 %, thunder 43 25 %〕; HP below 18000: 〔earth 32 20 %, poison 28 + poison 10 %, water 42 10 %, poison 28 15 %, spells sealed 5 %, earth 35 10 %, wind 30 10 %, thunder 43 20 %〕; HP below 27000: 〔poison 35 5 %, earth 32 10 %, poison 28 + poison 15 %, water 42 10 %, poison 28 10 %, spells sealed 10 %, earth 35 10 %, wind 30 10 %, thunder 43 20 %〕; else: poison 35 10 %, earth 32 10 %, poison 28 + poison 10 %, water 42 10 %, poison 28 10 %, spells sealed 10 %, earth 35 10 %, wind 30 10 %, thunder 33 10 %, thunder 43 10 % |
