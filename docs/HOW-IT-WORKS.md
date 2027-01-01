# How it works

## Design

The table changes no file of the game. Apart from the two "Lent" entries (see below) it does not touch the game's memory. It has two parts:

1. **The table** (`KCD2-GameModHelper.CT`): Auto Assembler entries that only contain `{$lua}`. Ticking one writes a line to `state.cfg`.
2. **A small mod** in the game's own `Mods` folder: a Lua script, a table of 126 buffs and hidden perks. Once a second the script lets the game read `state.cfg` and switches the matching buffs on or off.

Most cheats are ordinary buffs, like the ones potions use. A game update breaks them only when the meaning of a value changes, not when an address moves.

`state.cfg` holds `gmh begin <number>`, `gmh set <name> <value>` for switches, `gmh do <number> <name> <value>` for things that happen once, and `gmh end`. The mod remembers the number that was there when the game started and ignores that content, so every start begins with all cheats off. The script knows a fixed list of names and does not run text as code. Because the game reads the file with its own `exec` command, other console commands in it would run too: anybody who can write to your game folder could use that, as with any mod.

**Skill points** are hidden perks that override the game's rule values `MinPerkPoints` and `MaxPerkPoints` (normally 5 and 13 per skill). A perk is kept in a save, so the mod removes it when you switch the entry off and at every load. Buffs are marked as not persistent.

**Lockpicking, pickpocketing and smithing** use hidden perks too. They override rule values such as `PickpocketingMinChargeTime` or `BlacksmithingMaxCompletionGainFactor` and are removed when you switch the entry off and at every load.

**Faster smithing** first reads what one stroke gives in your game (0.02, or more with another smithing mod) and multiplies that.

**Crossbow:** a buff that raises the game's own reload speed (`rls`, also used by a perk of the game) 5, 7 or 10 times for light, medium and heavy crossbows. It is only active while a crossbow is in the hand.

**Reticle:** two settings of the game, `wh_pl_ShowFireCursor` for bows, crossbows and hand guns, and `wh_ui_ShowNormalCursor` (the dot), which is off while no weapon is in the hand. Your own setting is put back when you switch the entry off, open the menu or leave the game.

**Good effects:** the game does not tell a script which effects are active, but removing one returns how many there were. The mod goes through a fixed list of 188 good effects ([`source/good_effects.txt`](../source/good_effects.txt), made by `good_effects.py`), a few per second, and gives an active one back from the beginning. Injuries, poison and drunkenness are not in the list.

**Easy lockpicking** raises the value `lio` (the hardest lock that opens without the minigame). The skill Master Thief sets it to 0.4, locks go from 0 to 1, and our value is 2. Two effects that set the same value: one of them wins, and not always the newer one. So the mod reads the value back every second and adds ours again until it counts. A few doors have a difficulty of 5; we left them as they are and did not test them.

**Stolen items:** the game has no function for it. It keeps the mark of the theft on that very piece, also when it is moved to somebody else and back. So the piece is removed and created again with the same number and condition. Since a game update the condition of weapons and armour also holds the grade (up to 0.1, 0.3, 0.6 and 1.0), and a created piece never gets more than 0.6. So a masterwork stays as it is. Also left alone: quest items ([`source/quest_items.txt`](../source/quest_items.txt), all items with `IsQuestItem` in the game's table), keys, and things without an owner, except the kinds that the game tags as "poached" or "harvester". The bag is looked through when the number of things in it changes, and every 5 seconds.

**Skills that exclude each other:** one extra file, `Data/game_mod_helper_skills.pak`, with an empty version of the game's table `perk2perk_exclusivity`. It is written only when you choose the entry and deleted when you choose "Forbid them again".

**The two "Lent" entries** work without the mod, because the game offers scripts only a reset to 0 for these counters. The game keeps one list with all its statistics, each with its name. The table looks for the pointer to this list in the data section of `WHGame.dll`. It recognises the list by its structure and names, not by a fixed address. Then ten times a second it compares `MeatsConsumed` or `AnimalsKilled` with the value from the moment you ticked the entry, and writes that value back when the counter went up. When the time played jumps, a save was loaded, and the value from that save counts from then on. Source: [`source/hold.lua`](../source/hold.lua).

## Files and folders

Everything is in one folder: `<game>/Mods/game_mod_helper/`

| File | Written by | When |
|---|---|---|
| `mod.manifest`, `Data/game_mod_helper.pak` | the table | only after you click Yes. Both are stored inside the table |
| `Data/game_mod_helper_skills.pak` | the table | only when you choose "Allow skills that exclude each other" |
| `state.cfg` | the table | when you tick something |

The mod writes nothing itself, only lines starting with `[GMH]` in the game's log `kcd.log`.

Commands the table starts: only one that creates this folder (`mkdir`). No network access, no administrator rights.

**How the folder is found:** on Windows from the path of `KingdomCome.exe`, on Linux from `/proc/<pid>/cwd`. If `Data/Scripts.pak` is not there, nothing is installed.

## Check it yourself

`python3 source/check_table.py` builds the table again and compares it with the published one, including the content of the packed mod. GitHub runs the same check on every change.
