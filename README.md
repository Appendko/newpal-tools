# newpal-tools: 新仙劍奇俠傳 (New PAL)

新仙劍奇俠傳的筆記和工具：給玩家、跑者，以及想做工具或修改遊戲的人。
Notes and tools for New PAL: for players, speedrunners, and people who make tools or change the game.

| | |
|---|---|
| **[繁體中文筆記](notes/zh-TW/README.md)** | 傷害、機率、按鍵、glitch 的原因、檔案格式 |
| **[Notes in English](notes/en/README.md)** | Memory addresses, chances, causes of glitches, file formats |
| **[modtool](modtool/README.md)** | 修改工具：改法術、道具、怪物的數字和名字，會先備份，可以還原。Modding tool (in Chinese): edit numbers and names of spells, items and monsters, with backup and restore |
| **[check/check.py](check/check.py)** | 顯示執行中遊戲的金錢、地圖、隊伍和背包，只讀取。Prints money, map, position, party and bag of the running game. It only reads |

## 修改工具 modtool
下載整個專案（綠色的 Code 按鈕 → Download ZIP），解壓縮後執行 `modtool/start.bat`。需要 Python 3.9 以上。請先讀[說明](modtool/README.md)。
Download the project (green Code button, Download ZIP), unpack it and run `modtool/start.bat`. Needs Python 3.9 or newer.

## check.py
Needs Windows and Python 3 (64-bit), nothing else. Start the game, then: `python check/check.py`, and compare with your screen.

## 發現錯誤？ Is something wrong?
請開 issue，寫下遊戲版本（主程式檔案大小）、你讀到的數字，以及畫面上看到的結果。
Please open an issue with your game version (size of the program file), what you read and what the screen showed. Correct information matters most here.

## 說明 About
這是玩家自製的計畫，和遊戲製作公司無關，不包含遊戲檔案。授權只涵蓋這裡的文字和程式，不包含遊戲本身。在競速中使用工具前，請先問過社群。
This is a fan project, not connected with the makers of the game. It contains no game files. The license covers only the text and code here, not the game. Please ask your community before using tools in a speedrun.
