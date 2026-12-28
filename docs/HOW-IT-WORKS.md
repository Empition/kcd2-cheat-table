# How it works

## Design

The table does not search or change the game's memory, and no file of the game is changed. It has two parts:

1. **The table** (`KCD2-GameModHelper.CT`): Auto Assembler entries that only contain `{$lua}`. Ticking one writes a line to `state.cfg`.
2. **A small mod** in the game's own `Mods` folder: a Lua script, a table of 116 buffs and 6 hidden perks. Once a second the script lets the game read `state.cfg` and switches the matching buffs on or off.

Most cheats are ordinary buffs, like the ones potions use. A game update breaks them only when the meaning of a value changes, not when an address moves.

`state.cfg` holds `gmh begin <number>`, `gmh set <name> <value>` for switches, `gmh do <number> <name> <value>` for things that happen once, and `gmh end`. The mod remembers the number that was there when the game started and ignores that content, so every start begins with all cheats off. The script knows a fixed list of names and does not run text as code. Because the game reads the file with its own `exec` command, other console commands in it would run too: anybody who can write to your game folder could use that, as with any mod.

**Skill points** are hidden perks that override the game's rule values `MinPerkPoints` and `MaxPerkPoints` (normally 5 and 13 per skill). A perk is kept in a save, so the mod removes it when you switch the entry off and at every load. Buffs are marked as not persistent.

## Files and folders

Everything is in one folder: `<game>/Mods/game_mod_helper/`

| File | Written by | When |
|---|---|---|
| `mod.manifest`, `Data/game_mod_helper.pak` | the table | only after you click Yes. Both are stored inside the table |
| `state.cfg` | the table | when you tick something |

The mod writes nothing itself, only lines starting with `[GMH]` in the game's log `kcd.log`.

Commands the table starts: only one that creates this folder (`mkdir`). No network access, no administrator rights.

**How the folder is found:** on Windows from the path of `KingdomCome.exe`, on Linux from `/proc/<pid>/cwd`. If `Data/Scripts.pak` is not there, nothing is installed.

## Check it yourself

`python3 source/check_table.py` builds the table again and compares it with the published one, including the content of the packed mod. GitHub runs the same check on every change.
