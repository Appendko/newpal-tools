# Step C: story and maps

## What the data allows (checked on all 8 talk files, 2027-01-02)
- Take apart + put together = the same bytes. With every 7th text changed in length, all commands, all table places and all 4,880 good jumps stay right, and changing back gives the original file.
- Texts: command 4 (speech, 5,395), 6 (283), 1, 2 (notices), 90 ("得到…", 885). 194 is a film name, not for editing.
- Gifts: 128 (thing, count), nearly always right after "得到…" (8, 9, 59, 90, 59, 14, 128). The name in that text is plain text, so the tool must change both together.
- Bytes of text: Big5, marks %N (new line), %C5/%C6 (colour), %K, %S0; end %Q.
- Saves keep script numbers, not places (CODE, countdown script). Still to be tested: a save made in the middle of an event.

## Parts, each leaves the tool working
1. DONE 2027-01-02, seen in the game (DVD). **Words and gifts**: new group 劇情 (one row per event, with its first words; search by words), new group 寶物 (every 128: thing and count; "得到…" follows by itself). Files talk1-8.dat.
2. DONE 2027-01-02, seen in the game (DVD). **Fights, shops and money in the story**: 777 (which fight, which shop, or a battle script that gives something); 30 / 31 / 33 between 779 (0,0) and 779 (0,1) = money given, paid, and the check before paying. The amount is a signed number of 16 bits: 32767 is the most.
3. DONE 2027-01-02, seen in the game (DVD, new game). **People and events on maps**: `newpal_mod/places.py`, maps.dat. Records have a fixed size, so edits are in place. Keys `role:<number>` (unique) and `scene:<map>`. Saves keep their own people: an edit shows only in a new game. Look + movement + direction must be a set the original uses (error window otherwise); people posed by the story (command 10) get a warning, since the tool does not check each pose there. Not offered: other map, new people.
4. DONE 2027-01-02, seen in the game (DVD; moving an old step only checked in the files). **Order of steps**: `newpal_mod/steps.py`. Only whole units move (speech with portrait, notice, 得到…, money, shop, sound, wait). Everything else is the skeleton and stays complete and in order. A gap between two skeleton commands is open (ground of the speeches shown), closed, or takes nothing. New units close and open the ground themselves.
   - Limit: the game reads 0x8000 bytes from the start of an event or jump target (0x445BA7), so a stretch without an end or jump may not grow above 0x7000. Longest original: 18,157.
   - Not offered: choices, flags, walking, portraits for new speeches, new events.

## New items and spells (done 2027-01-02, `newpal_mod/copies.py`)
A new number needs a record in gitem.dat / gmagic.dat, an entry in GeIndex.dat, and for items a picture entry in all_item.act. See DAT_FORMATS.md.
- `Changes.copies` = {new number: (old number, number of its picture)}. `Changes.root` is the original, `Changes.base` the original plus the new records, so every other check works with new things without knowing about them.
- The number is chosen by the tool: first in the same block of 50, never in a range that the program reads as worn equipment. A mod file may only use numbers the tool itself could choose.
- An item that is used on the map stays on its side of the line between "acts at once" (3001-3904, 3907) and "asks who gets it" (all others). Found on Steam's screen after the first version had it wrong.
- A new weapon is only for 李逍遙 (the class of a weapon comes from its number, and an unknown class is drawn as 李逍遙).
- A new thing that is still used somewhere cannot be removed.
- The running game locks all_item.act: looking at a folder must not need it.

## Rules
- New module `newpal_mod/story.py`, no other module knows the layout of talk files. Same undo, mod file, install, backup as the .dat records.
- Key of a change = file, event number of the command (the nearest table start before it) and its count among ALL commands of that event (changed in part 2, so that later parts do not shift it), never a byte position: then mod files survive changes of length.
- Only the changed command is replaced; everything else is copied, also the 12 bad jumps of the original.
- A text is refused when Big5 cannot write it or when a mark is broken. The page shows how long a line may be; the real limit of the speech box must be measured on the screen.
- Install refuses when reading the new file again does not give the same list of commands.
