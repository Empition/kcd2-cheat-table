# Test results

Kingdom Come: Deliverance II 1.5.6 (Epic, GE-Proton 11-19, Cheat Engine 7.7.3.1 Linux trial), 28 Dec 2026, version 0.1.0.
Measured in the running game with a separate test build that can answer questions. The published build differs only by missing that part.

**Seen in play, on and off**
- One-hit kills: an armoured guard kept 100 health after normal hits and died at the first hit with the cheat
- God mode: 100 health in the fight; dead within seconds without it
- Empty enemy stamina: 0 for the guard in the fight
- No fall damage: 10 m fall, 100 -> 58 health without, 100 with. No injuries: bleeding and two injured legs gone
- Zero weight: carried weight 11111 -> 0, the "overloaded" symbol goes and comes back
- Jump height 4: 1.0 m -> 4.0 m. Movement speed x2: 1.9 -> 3.9 m/s
- Skill points 40: 27 free points per skill, 527 in total; back to 5 to 13 when off
- Horse stamina: set to 10, full again at the next check (without the cheat 98 of 149)
- Money set to 5000 and 6000 groschen, items to 7, 50 and 1000: exact
- Save now: a new save file was written

**Only the game's own values read, on and off**
- XP multipliers 5 and 10, "infinite" 10000, reputation, wear 0, noise, conspicuousness and visibility at the minimum, energy and nourishment 100, dice values 1, freeze time 0, time speed x10, game speed 1.5, weight +100 %

**Installer:** tried in the real Cheat Engine with the mod folder removed. It asked first, the installed files were identical, and the cheats worked after one restart.

**Not tested:** a real dice game, horse sprint while riding, freshness over time, XP gain in play, damage multiplier and challenge entries in a fight, Windows, Steam, GOG.

## Version 0.1.1, 28 Dec 2026: free Cheat Engine for Linux
Not repeated in the real game: the mod is unchanged, only the table was changed.
With a stand-in for the game, in 1.3.1: install question (yes and cancel), number with a comma, cancel, text instead of a number, one-time entries, untick.
Not tested again in the official Cheat Engine: it uses the same code as the Cyberpunk table, which was.

## Version 0.1.2, 30 and 31 Dec 2026: Mods/mod_order.txt
- In the game (1.5.6, Epic, GE-Proton 11-19, Nobara 44) with an empty mod_order.txt: the log said "0 mods enabled" and no cheat worked. After "Yes" and a restart: "1 mods enabled", money 1000 and weight 0 in the inventory. This was tried with a test build of the table that has the same repair. Table 0.1.2 itself, 31 Dec, with the repaired list: money and weight 0 work in the game.
- Without the game: a list with other mods and Windows line ends keeps its lines, ours is added at the end; a list that already names us is not touched.
- Program used: Cheat Engine Extended 0.0.1. During the tests it was still called "Extended 1" (30 Dec) and "Extended 2" (31 Dec). After Extended 2 only the name, the version, the web addresses and the installer were changed.

## Version 0.1.3, 31 Dec 2026: Lent
In the game (1.5.6, Epic, GE-Proton 11-19, Nobara 44) with Cheat Engine Extended 0.0.2. The counters were read from outside 20 times a second.
- Eating meat: off 37 -> 38; on 38 -> 39 -> 38 within 0.2 seconds, "Food eaten" goes on counting; off again 37 -> 38
- Killing an animal: off 85 -> 86; on 85 -> 86 -> 85 within 0.2 seconds
- Loading other saves with the meat entry on: 38 -> 1 -> 37, every save kept its own number
- After these tests only comments in the table's script were changed.
- The finished file again, 1 Jan 2027, both entries on: meat 38 -> 39 -> 38 and animals 85 -> 86 -> 85, each within 0.2 seconds
- Not tested: Windows, Steam, GOG, the official Cheat Engine, the achievement itself. If the game saves within the 0.2 seconds after a meal or a kill, the higher number can end up in the save.

## Version 0.2.0, 1 Jan 2027
In the game (1.5.6, Epic, hardcore mode, GE-Proton 11-19, Nobara 44) with Cheat Engine Extended 0.0.2. Values were read with a separate test build that can answer questions; the published build differs only by missing that part. Nothing was saved during the tests.
- Good effects: 13 active ones were renewed, also those of another potion mod. Nighthawk removed once
- Energy and nourishment: do not go down, can go up. Always clean. Wear 0. Speech values at 50
- Hardcore: own position on the map, compass with directions
- Stolen items: 3 pieces became the player's, quest items stayed
- Poached goods (no owner, red hand in the inventory): 12 meat, 2 kidneys and 2 skins became the player's, same number and freshness, red hand gone; 3 other things without the right owner stayed. Tested with the finished file. After this change, goods stolen from a person were not tested again
- Skills that exclude each other: all 308 skills of the test could be given to the character after the restart
- All switches one after the other, on and off, by script: 37 buffs were really there while on and gone when off; 12 rule values and settings changed and came back; money, item amount, energy, nourishment, stamina, health and the Nighthawk removal gave the expected values
- Faster smithing x5 together with the mod "Easy Smithing" (0.2 per stroke): 1.0, so finished with one stroke
- Heavy crossbow: normally about 10 seconds to reload, with the entry it was loaded after holding the button for 2 seconds
- Reticle with empty hands: no dot while the entry is on, people and doors still show their text; crossbow drawn: dot there; put away: gone again. Not seen in the game: sword, fists in a fight
- Reticle with the crossbow: no dot with the entry off, a dot while aiming after the weapon was drawn again with the entry on
- Easy lockpicking, also right after loading a save: chests with a hard (0.79) and the hardest lock (1.0) and a door (0.6) opened by holding the key, no minigame
- Easy pickpocketing: 60 seconds after holding the key for 1.2 seconds, everything visible, 5 of 5 people when the pouch was aimed at, one bag taken unnoticed. Without the entry: 23 seconds after 4 seconds. Aimed next to the pouch: caught
- Stolen items, two chests: about 50 things, among them bows and crossbows of grade II and III and a worn sword of grade II: red mark gone, same grade, condition and number. 2 quest things stayed. In a bag with 7,300 things
- Crossbows: light, medium and heavy are loaded after holding the button for 2 seconds
- Zero conspicuousness, noise and visibility: the three values in the inventory show 0
- Only the game's rule values read, on and off: perfect, faster and skipped smithing
- Not possible: fast travel in hardcore mode (four ways tried), so there is no entry for it

The finished file in the game, 2 Jan 2027: 36 switches ticked by hand in Cheat Engine Extended 0.0.3, all on at the same time, no error; movement speed with its question; map position and compass seen.
The map, 2 Jan 2027, in the real game with the finished file: in the middle when it opens (also from the inventory), stays where the mouse moves it, also zoomed out. Lockpicking, pickpocketing, stolen items, the compass and the Nighthawk key (number pad 0) confirmed by a player in his own game.

Without the game, with a stand-in, in Cheat Engine Extended 0.0.3: 53 entries on and off one by one, what they write, and switching off again; the skills file; installing, updating, and a newer mod that an old table must not replace. Also: four cheats of this table with one shared hotkey go on and off together, also while the Cyberpunk table runs in a second tab.
