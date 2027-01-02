# New PAL modding tool: design (2027-01-01)

For people who edit the game. A randomizer may come later as one more module that produces a list of changes.

- Python 3.9 or newer, no extra packages, no `.exe`. The browser is only the screen. The program answers only on this PC (127.0.0.1, random port and key).
- First version: numbers and names of spells, things, monsters, heroes, level-ups; damage kind and power, and number changes (equipment bonuses) in battle scripts. Second version (2027-01-02): what a shop sells and the monsters of a fight may grow and shrink; all commands have names. Not yet: story scripts, maps, new or removed records.

| Module | Job |
|---|---|
| `files.py` | read and write the ten record files and GeIndex; untouched parts stay the same byte for byte |
| `names.py` | what each field means, how it may be edited, how sure we are |
| `commands.py` | names of all battle script commands (made from the notes) |
| `story.py` | texts and gifts of the story files talk1-8.dat |
| `steps.py` | order of an event: units that may move, gaps where something may be added |
| `copies.py` | new items and spells: free numbers, new record, index entry, picture |
| `places.py` | people and maps of maps.dat |
| `lists.py` | lists that may grow: shops and the monsters of a fight |
| `links.py` | what uses what |
| `changes.py` | the list of edits, the mod file (JSON), building the changed files |
| `install.py` | put into a game folder with a backup, take out again, export |
| `formulas.py` | damage before and after. Optional: the tool works without this file |
| `server.py`, `page/` | the screen |

Rules
1. Original files are never lost: the first install makes a checked backup inside the game folder (`newpal_mod_backup`). Every build starts from the backup, never from a changed file.
2. A mod file holds only the changes: record, field, old value, new value. Loading checks every old value; changes that do not fit are reported and left out.
3. Unknown fields are shown with their number and "unknown", and cannot be edited.
4. If the files were changed by something else after an install, the tool says so and does not write.
5. After building, the files are read again and compared with what was wanted before anything is written.
