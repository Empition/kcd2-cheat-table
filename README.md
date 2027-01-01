# Kingdom Come: Deliverance II Cheat Engine Table

A free table for [Cheat Engine](https://www.cheatengine.org/) with 58 entries, for game version **1.5**. **Single player only.** No other mod is needed.

![The table open in Cheat Engine](docs/images/2-table.png)

> **Honest status:** tested on Linux (Proton) with the Epic version 1.5.6. **Not tested yet on Windows, Steam or GOG.** If you try it there, please [tell us](../../issues).

## What you need

1. Kingdom Come: Deliverance II, version 1.5
2. Cheat Engine 7.x, or on Linux the free [Cheat Engine Extended](https://github.com/Empition/cheat-engine-extended) ([how to start it](#cheat-engine-for-linux))

**Back up your saves first.** The game saves by itself, and changed money, items, XP and skills stay in the save.

## How to use it, step by step

**1.** Download [`KCD2-GameModHelper.CT`](KCD2-GameModHelper.CT) (open the file, then the download button at the top right).

**2.** With the game running, open the file in Cheat Engine. It asks whether to run the Lua script: click **Yes**.

**3.** Click the **computer icon** at the top left, choose **KingdomCome.exe** and click **Open**. If it asks to keep the list, click **Yes**.

![KingdomCome.exe in the list of programs](docs/images/1-choose-game.png)

**4.** Tick any cheat. The first time, the table asks to install its small game mod. Click **Yes**, then **restart the game once**.

![The question before anything is installed](docs/images/3-install-question.png)

**5.** Load a save, choose the game in Cheat Engine again and tick what you want. **Tick = on, untick = off.** Some entries ask for a number.

![Skill points switched on: 527 free points](docs/images/4-skill-points.jpg)

## Cheat Engine for Linux

Version 0.2.0 of this table was made and tested with [Cheat Engine Extended](https://github.com/Empition/cheat-engine-extended), our free edition of the program by wleeaf. It is easy to [install](https://github.com/Empition/cheat-engine-extended#install).

This table has to write its choices to a file, and the program blocks that at first. So open it from the start menu with **Cheat Engine Extended (trusted tables)**.

The original [Cheat Engine for Linux 1.3.1](https://github.com/wleeaf/cheat-engine-linux) works too. Start it from a terminal like this:

```
CECORE_LUA_ALLOW_UNSAFE=1 ./CheatEngine-1.3.1-x86_64.AppImage KCD2-GameModHelper.CT
```

**Please note:** both ways switch off a protection. Scripts in *any* table you open in that window can then change files and run commands on your PC. Use it only for tables you trust, and start the program normally for everything else.

## All cheats

| Group | On / off | Once |
|---|---|---|
| Player | God mode, infinite health, stamina, energy and nourishment, energy and nourishment that do not go down but can go up, no injuries, no fall damage, zero weight, horse: infinite stamina and sprint | |
| Inventory | Items do not wear out, food does not spoil, always clean, stolen items become yours | Edit money, edit item amount |
| Potions and good effects | All good effects last forever: potions, perfume, bath house, food, beds, skills | Remove the Nighthawk effect (key: number pad 0) |
| Lockpicking and pickpocketing | Easy lockpicking, easy pickpocketing | |
| Speech | Win speech checks | |
| Smithing | Perfect smithing, faster smithing (1 to 10 times), skip smithing | |
| Bow and crossbow | Crossbow: reload in 1 to 2 seconds, reticle for weapons, none with empty hands | |
| Hardcore mode like normal mode | Your own position on the map, compass with directions and far quests | |
| Skills | | Allow skills that exclude each other, or forbid them again |
| Stats | Infinite stat XP, infinite skill and combat XP, multipliers for both, skill points, max reputation, reputation multiplier, zero noise, conspicuousness and visibility | |
| Enemies | Empty enemy stamina, one-hit kills, damage multiplier | |
| Game | Always win dice game, freeze daytime, time pass speed, game speed, movement speed, jump height | Save now, without Saviour Schnapps |
| Challenge | More enemy damage, less own damage, more stamina consumption, more weight | |
| Achievements | For "Lent": eating meat does not count, killing animals does not count | |

## Good to know

- All cheats are off again after every game start.
- **Good effects last forever:** an effect you have is renewed before it runs out. Side effects stay too. Nighthawk blinds you by day: press **number pad 0** to remove it once.
- **Crossbow:** hold the right mouse button to reload, as usual. Only crossbows get faster, not bows and hand guns. The **reticle** appears the next time you draw the weapon. With empty hands the dot in the middle of the screen is hidden while the entry is on.
- **Smithing:** do **not** use "faster" or "skip" during the smithing tutorial, the quest could get stuck.
- **Easy lockpicking:** hold the key on a locked chest or door, and it opens without the minigame, also medium, hard and very hard locks. A few story doors that are meant to stay shut stay shut. Opening is silent, but taking things out is still a theft if somebody sees it.
- **Easy pickpocketing:** the whole time is there at once (60 seconds, normally up to 30 and only after holding the key for several seconds), everything in the pocket is visible from the start, and things are taken without delay. Aim at the pouch. If you miss it, you can still be caught.
- **Stolen items:** about a second after you close the inventory, the red hand is gone. The piece is exchanged for the same one that is yours: same number, grade and condition. Meat and hides from **poaching** too. Left alone: quest items, keys, and masterworks (the best grade), because a new piece never gets that grade. A stolen piece that you wear goes into the bag, so put it on again.
- **Skills that exclude each other:** this entry adds one more small file to our mod folder. It counts after a restart of the game. Skills you have learned stay in your save.
- **Hardcore mode:** fast travel is not possible. We tried, the game does not send the fast travel points to the map.
- **Several cheats with one key:** in [Cheat Engine Extended](https://github.com/Empition/cheat-engine-extended) 0.0.3 or newer, hold Ctrl and click them, right-click, "Set the same hotkey for all...".
- **No injuries:** do not use it before the quest part where Henry must stop his bleeding at the start of the game. Without an injury you cannot bandage yourself, and the story stops there.
- **Item amount** asks for a part of the item's name in the game's files, for example `lockpick` or `dried_marigold`. You need at least one of it.
- **Lent** (finish the game without eating meat or killing animals): the game wants both counters at 0 at the end of the story. The two entries keep the counters as they are, they do **not** set them back to 0. So tick them **before** the first meat and the first kill, and after every game start. Your counters: Player > Statistics, *Meat eaten* (General) and *Animals killed* (Combat). That the achievement really comes at the end is not tested yet.
- Multipliers go in fixed steps. The nearest step is used.
- Not tested yet: reload time of light and medium crossbows, far quests on the compass, the number pad key, a real dice game, horse sprint while riding, food staying fresh over time, XP gain, the damage multiplier and the challenge entries in a fight.

## Remove it

1. Switch **skill points** off and save once. It is the only cheat that is kept inside a save.
2. Delete the folder `Mods/game_mod_helper` in the game folder.

## For IT professionals

- [How it works](docs/HOW-IT-WORKS.md): design, files it writes, how to check it
- [Test results](docs/TESTS.md): what was measured
- [Report a security problem](SECURITY.md)

## Who made this

Made by Empition, mostly with the AI assistant Claude. Unofficial: not connected with Warhorse Studios, Deep Silver or Cheat Engine. Also on [Nexus Mods](https://www.nexusmods.com/kingdomcomedeliverance2/mods/4298). For Cyberpunk 2077 there is [another table](https://github.com/Empition/cyberpunk-2077-cheat-table).

[Licence](LICENSE): free to use, change and share. **Nobody may sell it.**
