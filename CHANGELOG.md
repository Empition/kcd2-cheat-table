# Changelog

## 0.2.0 - 2 January 2027
21 new entries since 0.1.2:
- **All good effects last forever:** potions, perfume, bath house, food, beds and skills. And one entry (number pad 0) that removes the Nighthawk effect once.
- **Energy and nourishment** that do not go down, but can go up.
- **Inventory:** always clean, stolen and poached items become yours, with the same number, grade and condition. "Do not wear out" and "do not spoil" are two entries now.
- **Easy lockpicking:** locks open by holding the key, without the minigame. **Easy pickpocketing:** 60 seconds at once, everything visible.
- **Zero conspicuousness, noise and visibility** now really reach the lowest value. Before, 0 was the middle of the scale for conspicuousness.
- **Win speech checks, reticle for weapons** (and no dot with empty hands).
- **Crossbow: reload in 1 to 2 seconds** (a heavy one normally takes about 10).
- **Smithing:** perfect, faster (1 to 10 times), skip. Not during the smithing tutorial.
- **Hardcore mode:** your own position on the map (in the middle when you open it), compass with directions and far quests. Fast travel is not possible.
- **Skills that exclude each other** can be learned together.
- An old table no longer replaces a newer version of our game mod.
- The two "Lent" entries from 0.1.3, which was never published on its own.

**The game mod inside is new (0.2.0).** The table asks once if it may replace the old one. Then restart the game.
Tested in Kingdom Come: Deliverance II 1.5.6 (Epic, hardcore mode, Linux). Made for [Cheat Engine Extended](https://github.com/Empition/cheat-engine-extended) 0.0.3. Not tested: Windows, Steam, GOG.

## 0.1.3 - 1 January 2027
- **New group "Achievements" with two switches for "Lent"** (finish the game without eating meat or killing animals): *eating meat does not count* and *killing animals does not count*. While a switch is on, its counter stays as it is. It is never set back to 0. Asked for by llmoon on Nexus Mods, thank you.
- These two are the only entries that change something in the game's memory. They do not need the game mod.

The game mod inside is unchanged (still 0.1.0), so nothing has to be installed again. Tested in Kingdom Come: Deliverance II 1.5.6 (Epic, Linux) with [Cheat Engine Extended 0.0.2](https://github.com/Empition/cheat-engine-extended). Not tested: Windows, Steam, GOG, and the achievement itself, because it needs a whole playthrough.

## 0.1.2 - 31 December 2026
- **Cheats did nothing although they were ticked, for example after using Vortex.** When the file `Mods/mod_order.txt` exists, the game loads only the mods named in it. The table now sees that our mod is missing there, asks, and adds it. Then restart the game once.
- If you use Vortex, a new "deploy" can remove the line again. The table then asks again.

The game mod inside is unchanged (still 0.1.0). Tested in Kingdom Come: Deliverance II 1.5.6 (Epic, Linux) with an empty list: repaired, then money and weight worked.
Made and tested with [Cheat Engine Extended 0.0.1](https://github.com/Empition/cheat-engine-extended).

## 0.1.1 - 28 December 2026
Now works in the free [Cheat Engine for Linux by wleeaf](https://github.com/wleeaf/cheat-engine-linux) (tested with 1.3.1) too.
- Entries that ask for a number ("set to", multipliers) always used the preset number there, because that program has no question window. The table now shows its own.
- The question before installing is really asked there. Before, that program answered "Yes" by itself.
- One-time entries untick themselves there.

The game mod inside is unchanged (still 0.1.0), so nothing has to be installed again. The official Cheat Engine keeps its own question windows (this part was tested with the Cyberpunk table).

## 0.1.0 - 28 December 2026
First public version: 37 entries, built-in installer that asks first.
