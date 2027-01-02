# Findings: items and incense

[Index](README.md) | [繁體中文](../zh-TW/FINDINGS.md)

Everything here was seen in the running **DVD version** (2027-01-01). The Steam version was not tried for this page.
Addresses are in [ADDRESSES.md](ADDRESSES.md).

## Incense

| | 驅魔香 (item 3904, repels) | 十里香 (item 3903, attracts) |
|---|---|---|
| Story flag while it works | 3002 | 3003 |
| Flag after the time is up | off | **still on** |

- **十里香 does not stop when its time is up.** The timer ends, but flag 3003 stays on, also after saving and loading. Lighting 驅魔香 switches it off, and 驅魔香 ends properly.
  We let it burn for its full time in a place without monsters, without changing any memory.
- In a maze (map 224), a monster that wandered away in two other runs (without incense, and after 驅魔香 ran out) came straight at the party after 十里香's time was up. This was one run each, so the flag is the stronger evidence.
- **No saving while incense burns.** The save page says 目前不可存檔！
- The timer stands still in the menu and in fights. "One minute" took 64 seconds on the map.
- How to repeat it: light 十里香 in a safe place, wait until `0x56AB80` is -1, and look at flag 3003 (byte `0x50D2F3`, bit 3).

## Items in battle

- An item leaves the bag **when the command is confirmed**, not when it is used. With one 止血草 left, the count was 0 before anything played, and the next person no longer had it in the list.
- Esc back to the person who chose it brings it back.

## The limit of 99

- Taking off a piece of equipment while the bag already holds 99 of it **loses the piece**. Tried with 沖天冠: 98 became 99, and 99 stayed 99.
  (We set the bag to 98 and 99 by writing memory; putting on and taking off was done through the game's own menu.)

## Selling

- The sell page does not show a copy. Opening it **moves** what can be sold out of the bag into the shop's list; closing it moves the rest back.
  A tool that reads the bag sees those items missing meanwhile.
