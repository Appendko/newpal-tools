# Story commands and fight script fields

[Index](README.md) | [繁體中文](../zh-TW/STORY_COMMANDS.md)

The story in `talk1.dat`–`talk8.dat` is a row of commands: a number, then its values. These are all 135 that the game uses.

Where the names come from: the old files of SWD3 (軒轅劍參) use the same story language, and its Steam version has the same scenes as readable scripts. Lining up the same scene from both gives the name of each number, which was then checked in New PAL's program. DATA = only this comparison, or the use in the files; CODE = read in New PAL's program; GAME = seen on the screen.

## Story commands

| No. | Name in SWD3 | Meaning | Proof |
|---|---|---|---|
| 1 |  | speech, older form | CODE |
| 2 |  | speech, older form | CODE |
| 90 | `Print` | speech, another frame | GAME |
| 4 | `Print` | a line of speech | GAME |
| 6 |  | message box: a line at a given place (who, portrait, x, y, ..., text) | CODE |
| 7 | `DLGNoPass` | next line: slow text | DATA |
| 8 | `DLGHoldTime` | next line: closes by itself after n frames | GAME |
| 9 | `DLGNoCloseKey` | next line: no closing by key | DATA |
| 80 | `DLGNoFrame` | next line: no frame | DATA + CODE |
| 104 | `WORD_ON_HEAD` | next line: above the head (offset x, y) | DATA + CODE |
| 105 | `FitSize` | next line: frame fits the text | DATA |
| 160 |  | option for the next line, effect not known | CODE |
| 10 | `ChangeQQ` | change action (who, action, direction) | DATA + CODE |
| 11 | `ChangeDIR` | change direction | DATA + CODE |
| 14 | `WaitDLG` | wait for the end of the speech | DATA + CODE |
| 15 |  | go to | GAME |
| 18 | `Unlock` | give the control of a person back | DATA |
| 20 | `BatchMove` | several people walk (count, each: who, x, y) | GAME |
| 169 | `BatchMove2` | the same with 3 more numbers each | DATA |
| 21 | `GetFlag` | if flag on, go to | GAME |
| 22 | `not GetFlag` | if flag off, go to | GAME |
| 23 |  | if all flags on, go to | GAME |
| 24 |  | if any flag on, go to | GAME |
| 25 | `FlagOn` | flag on | GAME |
| 26 | `FlagOff` | flag off | GAME |
| 27 | `GotoMap` | change map | GAME |
| 38 | `RoleDisable` | take a person off the map | GAME |
| 39 | `RoleEnable` | put a person on the map | GAME |
| 40 | `RoleMove` | walk to | DATA + CODE |
| 41 | `GetBTNSelect` | go to by the choice made | GAME |
| 45 | `ChangeACT` | change the set of pictures | DATA + CODE |
| 50 | `ScrollMap` | scroll by | DATA + CODE |
| 70 | `ScrollMapD` | scroll to a place | DATA + CODE |
| 73 | `ScrollMapToRole` | scroll to a person | DATA + CODE |
| 51 | `ScrollMapWait` | wait for the scrolling | DATA + CODE |
| 52 | `FadeScreen` | colour of the picture from r g b to r g b in n frames | GAME |
| 53 | `FadeWait` | wait for the colour | GAME |
| 54 | `SeekACT` | look up another action (who, action) | DATA + CODE |
| 58 | `PlayACT` | show a picture (x, y, picture, action). 9012 = the blue ground of speech | GAME |
| 153 |  | as 58, second set | CODE |
| 784 |  | take the picture away (picture, action) | GAME |
| 59 | `PlaySound` | sound | DATA + CODE |
| 60 | `ScreenShow` | picture on again | GAME |
| 61 | `ScreenHide` | picture black | GAME |
| 62 | `ChangeRoleMap` | put a person on another map | DATA |
| 63 | `ScreenShack` | shake the picture (list of moves, ends with FF00) | DATA + CODE |
| 64 | `ScreenShackStop` | stop shaking | DATA + CODE |
| 94 | `ScreenLock` | the picture no longer follows the hero | DATA |
| 95 | `ScreenUnlock` | it follows again | DATA |
| 65 | `AddParty` | a person follows the hero | GAME |
| 66 | `RemoveParty` | no longer follows, stays on the map | GAME |
| 67 | `Delay` | wait, in milliseconds | GAME |
| 68 | `RoleShow` | show a hidden person | GAME |
| 69 | `RoleHide` | hide (still there, not seen) | GAME |
| 71 | `AddHeadSign` | bubble beside the head (who, kind: 1 thinking, 3 !!) | GAME |
| 72 | `DelHeadSign` | take the bubble away | GAME |
| 75 | `RoleLock` | take control of a person | DATA |
| 76 | `TurnFace` | turn to (who, whom) | DATA + CODE |
| 77 | `SetRoleSpeed` | walking speed | DATA + CODE |
| 79 |  | a picture flies from tile to tile (picture, action, from, to, speed) | DATA |
| 208 |  | wait until the picture of 79 has arrived | DATA |
| 87 |  | go to one of several, by chance | CODE |
| 100 | `ChangeScript` | give a person another event | DATA + CODE |
| 101 | `SetMoveHISpeed` | smoother walking (who) | DATA |
| 102 | `SAR_ROL` | counts as a thing (flag 0040) | DATA + CODE |
| 117 |  | blocks always (flag 0010) | CODE |
| 140 | `SAR_TurnFace` | turns to the player (flag 0800) | DATA + CODE |
| 145 | `SAR_EVENT` | starts when touched (flag 2000) | DATA + CODE |
| 146 | `SAR_Shadow` | shadow (flag 0100) | DATA + CODE |
| 174 |  | can be walked through (flag 4000) | CODE |
| 106 | `TILPA2` | wait until the picture of 58 is past number n | DATA + CODE |
| 154 |  | as 106, for 153 | CODE |
| 107 | `TILPA1` | wait until the action of a person reaches picture n | DATA + CODE |
| 112 |  | wait until no speech or picture is left | CODE |
| 114 | `StoryMusic` | music of the scene | DATA + CODE |
| 137 | `StoryMusicOff` | back to the music of the map | DATA + CODE |
| 141 | `MusicFadeMode` | how music fades | DATA + CODE |
| 123 | `SceneMusic` | change the music of a map | DATA + CODE |
| 118 | `DLGClose` | close the last speech of a person | CODE |
| 139 | `WaitDLG3` | wait for speech, another kind | DATA |
| 120 | `TakeActData` | hold one picture of an action | DATA + CODE |
| 126 | `CheckQQ` | if a person is in this action, go to | DATA + CODE |
| 128 | `AddItem` | give a thing | GAME |
| 129 | `GetItemCount` | if the thing is there, go to | DATA |
| 130 | `not GetItemCount` | if not, go to | DATA |
| 168 | `not CheckEquip` | if nobody wears it, go to | DATA |
| 132 |  | put on or take off (who, 0 on / 1 off, thing); what comes off goes back to the bag | CODE |
| 138 | `GetRoleToPosDistance` | if near a place, go to | DATA + CODE |
| 204 |  | if two people are near, go to | CODE |
| 142 | `TimeLimit` | countdown (min, s, event) | GAME |
| 143 |  | stop the countdown | GAME |
| 147 |  | flag 70 on | CODE |
| 163 |  | if not on this map, go to | CODE |
| 164 |  | if on this map, go to | GAME |
| 177 | `Clump` | the party gathers on the hero | CODE |
| 178 | `BatchMovePenetrate` | walks through walls | DATA + CODE |
| 194 | `PlayVedio` | play a film | CODE |
| 196 |  | wait for the end of the film | CODE |
| 197 |  | value of a person = | CODE |
| 198 |  | value of a person += | CODE |
| 200 |  | if value >=, go to | CODE |
| 201 |  | if value <=, go to | CODE |
| 202 |  | if value =, go to | CODE |
| 203 |  | go to by value | CODE |
| 206 |  | another person is the one you steer | CODE |
| 207 |  | if somebody follows the hero, go to | CODE |
| 211 |  | the followers are drawn normally again (flag "transparent" off) | CODE |
| 212 |  | the followers become transparent (flag on) | CODE |
| 216 | `AddHead` | show a portrait (picture, face, x, y) | GAME |
| 217 | `DelHead` | take the portrait away | GAME |
| 28 | `ChangePath` | give a person another walking script | DATA |
| 29 |  | variable = | CODE |
| 30 |  | variable += | CODE |
| 31 |  | variable -= (not below 0) | CODE |
| 783 |  | variable /= | CODE |
| 32 |  | if variable >=, go to | CODE |
| 33 |  | if variable <=, go to | CODE |
| 184 |  | as 32, for big numbers | CODE |
| 55 |  | this person is always drawn on top (who) | CODE |
| 56 |  | normal drawing order again (who) | CODE |
| 57 |  | this person is always drawn lowest (who) | CODE |
| 165 |  | if the number of a thing is >=, go to (thing, number) | CODE |
| 166 |  | if the number of a thing is <=, or there is none, go to (thing, number) | CODE |
| 167 | `CheckEquip` | if somebody wears it, go to | DATA |
| 131 |  | learn a spell; negative number = forget it (who, spell). Used once: 李逍遙 forgets 6253 | CODE |
| 215 |  | end the talk of this person | CODE |
| 144 |  | back to the title screen ("Now Loading" first; the cursor is on load if a save exists). Used only in the three endings | CODE |
| 778 |  | if 李逍遙 has full HP and MP run this event, otherwise fight script 8001 heals the whole party | CODE |
| 780 |  | put a moving picture on the screen until 781 (slot, picture, action, x, y) | CODE |
| 781 |  | take the picture of 780 away (slot) | CODE |
| 786 |  | close all speech boxes and portraits | CODE |
| 777 | `StartBattle` | fight (2000-3000) or shop (58000 and up) | GAME |
| 779 |  | money into a variable | CODE |
| 1026 |  | start of a part | GAME |
| 65535 | `SceneBreak` | end | GAME |

## Fight script fields

Scripts of moves, items, monsters and fights use another set of numbers (hexadecimal).

| Field | Meaning | Proof |
|---|---|---|
| 2001 | run another script | CODE |
| 2002 | return | CODE |
| 2004 | show an effect picture (who, offset ..., picture, action ...) | CODE |
| 2005 | put a monster (monster, place) | DATA |
| 2006 | take somebody out of the fight | CODE |
| 2007 | choose the target | CODE |
| 2009 | wait until effects and numbers are done | CODE |
| 200A | zoom (width and height that are seen) | CODE |
| 200B | change a value (who, which, amount) | GAME |
| 200C | script run when the whole party is down (1601 = lost) | CODE |
| 200D | script run when all enemies are down (1600 = won) | CODE |
| 200E | the fight ends: won (mark 1000) | CODE |
| 200F | the fight ends: lost (mark 1001) | CODE |
| 2010 | the round script of this fight, run every round (almost always 1602) | CODE |
| 2011 | status on or off | CODE |
| 2013 | fight mark on or off | GAME |
| 2014 | place (number, x, y) | DATA |
| 2015 | damage (kind, power) | GAME |
| 2016 | add a script with a timer | CODE |
| 2017 | take it away again | CODE |
| 2018 | run at a certain round | CODE |
| 2019 | compare a value of somebody (test, who, number of the value, amount, way if true, way if not); HP against -1 = against a third of max HP | CODE |
| 201A | steal | GAME |
| 201B | fight switch on or off (number, 1/0) | CODE |
| 201C | ask a fight switch (negative number: story flag), two ways on (number, 0/1, steps if yes, steps if no) | CODE |
| 201D | new variable | CODE |
| 201E | calculate with a variable | CODE |
| 201F | condition | CODE |
| 2020 | set or clear a mark | CODE |
| 2022 | is it this person | CODE |
| 2024 | move | CODE |
| 2025 | change the look | CODE |
| 2026 | ask for a status, two ways on | CODE |
| 2029 | next line closes by itself after n frames (as story 8) | CODE |
| 202A | next line: no closing by key (as story 9) | CODE |
| 202B | next line: no frame (as story 80) | CODE |
| 202C | option for the next line, effect not known | CODE |
| 202D | next line: frame fits the text (as story 105) | CODE |
| 202E | option for the next line (as story 160) | CODE |
| 202F | open a box for speech (number, style, ..., place and size); an old box with this number goes first | CODE |
| 2030 | close the box (number, 2 = at once) | CODE |
| 2032 | wait for the end of the speech (as story 14) | CODE |
| 2033 | show a portrait (as story 216) | DATA |
| 2034 | take the portrait away (as story 217) | DATA |
| 2035 | close the last speech (as story 118) | CODE |
| 2037 | stop the music (before a new track) | CODE |
| 2038 | sound | CODE |
| 2039 | wait until no sound is playing | CODE |
| 203A | add a picture to somebody (2/3, who, picture, action, x, y) | CODE |
| 203B | take the picture of 203A away | CODE |
| 203C | has this person left the fight, two ways on | CODE |
| 203D | somebody leaves the fight | CODE |
| 203E | change the picture and the action of somebody (3, who, ..., picture, -1 = their own, action) | CODE |
| 203F | take picture n of somebody away | CODE |
| 2040 | go n steps on | CODE |
| 2041 | give a thing or money | CODE |
| 2042 | a thing the shop sells | DATA |
| 2045 | learn a spell | CODE |
| 2046 | run a story event afterwards (number) | CODE |
| 2047 | the fight ends without winner (mark 1002), for acted scenes | CODE |
| 2048 | set one of ten numbers kept with a person (3, who, 0-9, number); 2, 3 = shift of the picture, 5, 6 = distance of the speech box from the speaker (x, y), the others are not used | CODE |
| 2049 | start a timed effect | CODE |
| 204A | wait until all timed effects are over | CODE |
| 204B | put a person at a place (3, who, standing place or -1, x, y); -1, 0, 0 = back to their own | CODE |
| 204C | story flag on or off | CODE |
| 204D | combining: group of a thing | DATA |
| 204E | combining: result of two groups | DATA |
| 204F | combining: result with 蠱卵 | DATA |
| 2050 | colour of the whole picture (r, g, b) | CODE |
| 2051 | wait n frames | CODE |
| 2052 | which kind of weapon somebody holds, two ways on (who, kind, yes, no): 0 sword, 1 blade, 2 none, 3 staff, 4 whip, 5 玄冥寶刀 | CODE |
| 2053 | 靈葫: thing and points | DATA |
| 2054 | takes the 靈葫 points (value 125) of the target into the total of the fight | CODE |
| 2055 | does somebody wear this thing, all six places, two ways on (who, thing, yes, no) | CODE |
| F036 | play music (file name) | DATA + CODE |
