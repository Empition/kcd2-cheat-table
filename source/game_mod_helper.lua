-- Game Mod Helper: cheats for Kingdom Come: Deliverance II (single player)
-- The Cheat Engine table writes state.cfg; this script lets the game read it once a second.
GMH = { version = "0.2.0", want = {}, next = {}, active = {}, done = {}, gen = 0, tick = 0, mem = {}, floor = {}, haveperk = {} }
local G = GMH
local FILE = "exec Mods/game_mod_helper/state.cfg"
local MONEY = "5ef63059-322e-4e1b-abe8-926e100c770e"
local INJURIES = {
  "10fc25ca-c095-44c6-b88b-d54ad58ab0a6", "34f0885b-7287-4881-907f-f19751a5e831", "37d59205-3782-446d-b32e-89a9f786725d",
  "738f8a07-c5fd-4687-9408-34ffb0bcd17e", "c48e48e2-ae85-4429-9dd6-4fb94c388001", "ce3737db-b0a3-459d-8d47-d58695d58be3" }

local function say(t) System.LogAlways("[GMH] " .. tostring(t)) end
G.say = say
local function try(what, f, ...)
  local ok, r = pcall(f, ...)
  if not ok and not G.told then G.told = {} end
  if not ok and not G.told[what] then G.told[what] = true; say("ERROR " .. what .. ": " .. tostring(r)) end
  return ok and r or nil
end
G.try = try

local function hero() if player and player.soul then return player end end
local function horse()
  local id = try("horse", function() return player.player:GetPlayerHorse() end)
  if not id then return end
  local e = try("horse entity", function() return XGenAIModule.GetEntityByWUID(id) end) or try("horse entity 2", function() return System.GetEntity(id) end)
  if e and e.soul then return e end
end

-- Buffs ------------------------------------------------------------------
-- GMH_BUFFS[name] = guid, or { {value, guid}, ... } for steps
local function buffid(name, value)
  local b = GMH_BUFFS[name]
  if type(b) ~= "table" then return b end
  local best
  for _, s in ipairs(b) do if not best or math.abs(s[1] - value) < math.abs(best[1] - value) then best = s end end
  return best[2], best[1]
end
local function drop(key)
  local a = G.active[key]
  if a then
    G.active[key] = nil
    if a.who and a.who.soul then try("drop " .. key, function() a.who.soul:RemoveAllBuffsByGuid(a.id) end) end
  end
end
local function hold(key, who, name, value)
  if not who then return end
  local id = buffid(name, value or 1)
  local a = G.active[key]
  if a and a.id == id and a.who == who then return end
  drop(key)
  try("buff " .. name, function() who.soul:RemoveAllBuffsByGuid(id); who.soul:AddBuff(id) end)
  G.active[key] = { id = id, who = who }
end

-- Entries that are only a buff: state name -> buff name
local PLAIN = { "god", "inf_health", "inf_stamina", "inf_energy", "inf_food", "no_injuries", "no_fall", "zero_weight",
  "durability", "no_spoil", "no_dirt", "speech", "easy_lock", "easy_pick", "fix_food", "fix_energy", "no_noise", "no_consp", "no_vis", "dice", "one_hit", "inf_stat_xp", "inf_skill_xp", "max_rep" }
local STEP = { "stat_xp_x", "skill_xp_x", "rep_x", "dmg_x", "speed_x", "enemy_dmg", "less_dmg", "more_stamina", "more_weight" }

-- Settings of the game. want() collects what the entries need, settle() sets it and puts everything else back
local old, need = {}, {}
-- Most settings of the game are closed to scripts (it ignores the change), these are not
-- (the game looks at the reticle setting when a weapon is drawn)
local SETTINGS = { reticle = { wh_pl_ShowFireCursor = 1 } }
local function settle()
  for name, value in pairs(need) do
    if old[name] == nil then old[name] = System.GetCVar(name) end
    if old[name] ~= nil and tonumber(System.GetCVar(name)) ~= tonumber(value) then System.SetCVar(name, value) end
  end
  for name, value in pairs(old) do
    if need[name] == nil then System.SetCVar(name, value); old[name] = nil end
  end
end

-- Reticle only for weapons: the game's own dot ("Show cursor dot" in its settings) is off while no weapon is in the hand. Four times a second,
-- so that it is there when you have drawn. The player's own setting comes back with the menu, because the game saves its settings there.
local DOT, mydot = "wh_ui_ShowNormalCursor", nil
local function armed(p)
  if not p.human:IsWeaponDrawn() then return false end          -- fists count as drawn in a fight, so look for an item too
  return (ItemManager.GetItem(p.human:GetItemInHand(0)) or ItemManager.GetItem(p.human:GetItemInHand(1))) ~= nil
end
function G.showdot() if mydot ~= nil then System.SetCVar(DOT, mydot); mydot = nil end end
function G.dot(gen)
  if gen ~= G.dotgen then return end
  local p = hero()
  if not (G.want.reticle and p) then G.dotgen = nil; G.showdot(); return end
  if try("weapon", armed, p) then G.showdot()
  elseif mydot == nil then mydot = System.GetCVar(DOT); System.SetCVar(DOT, 0) end
  Script.SetTimer(250, function() G.dot(gen) end)
end

local function state(who, name, v) try("state " .. name, function() who.soul:SetState(name, v) end) end

local function near(radius, f)
  local list = System.GetEntitiesInSphere(player:GetWorldPos(), radius) or {}
  for _, e in pairs(list) do
    if e ~= player and e.soul and e.actor and not (e.actor.IsDead and e.actor:IsDead()) then f(e) end
  end
end

-- skill points: only our own hidden perks are added and removed; value nil = remove
function G.points(value)
  local p, best = hero(), nil
  if value then for _, s in ipairs(GMH_PERKS) do if not best or math.abs(s[1] - value) < math.abs(best[1] - value) then best = s end end end
  for _, s in ipairs(GMH_PERKS) do
    p.soul:RemovePerk(s[2])   -- harmless when it is not there
  end
  if best then p.soul:AddPerk(best[2]) end
end

-- hidden perks of ours that change one of the game's rule values
function G.hidden(name, on)
  on = on and true or false
  if G.haveperk[name] == on then return end
  for _, id in ipairs(GMH_RULES[name]) do
    player.soul:RemovePerk(id)                           -- harmless when it is not there
    if on then player.soul:AddPerk(id) end
  end
  G.haveperk[name] = on
end

-- how much faster the crossbow in the hand is reloaded; nil = something else is in the hand
local RELOAD = { light = 5, medium = 7, heavy = 10 }
function G.crossbow(p)
  for hand = 0, 1 do
    local it = ItemManager.GetItem(p.human:GetItemInHand(hand))
    local name = it and string.lower(ItemManager.GetItemName(it.class) or "")
    if name and string.find(name, "crossbow") then
      for kind, times in pairs(RELOAD) do if string.find(name, kind) then return times end end
      return RELOAD.medium
    end
  end
end

-- Faster smithing multiplies what one stroke gives in your game, also when another mod has already changed it. Returns the step to use
function G.faster(times)
  if not G.stroke then
    G.hidden("smith_skip", false)
    for i = 1, #GMH_SMITH do G.hidden("smith_fast_" .. i, false) end
    G.stroke = tonumber(RPG.BlacksmithingMaxCompletionGainFactor)
  end
  local want = G.stroke * math.max(1, math.min(10, times))
  if want <= G.stroke then return nil end
  for i, v in ipairs(GMH_SMITH) do if v >= want - 0.0001 then return i end end
  return #GMH_SMITH
end

-- nourishment and energy: never down, but free to go up
function G.fixed(p, w)
  for key, name in pairs({ fix_food = "hunger", fix_energy = "exhaust" }) do
    if w[key] then
      local v = p.soul:GetState(name)
      if v then
        if G.floor[name] and v < G.floor[name] - 0.01 then state(p, name, G.floor[name]) else G.floor[name] = v end
      end
    else G.floor[name] = nil end
  end
end

-- Good effects last forever: every active one starts again from the beginning, long before it runs out. The game does not tell a script
-- which effects are active, but removing one returns how many there were. A few are looked at per second, each about every 18 seconds.
-- One that ran out in between, because you slept or waited, comes back. One that was taken away earlier (a cleansing potion, a stronger
-- potion of the same kind) stays away. GMH_GOOD = { {guid, seconds, kind, 1 = counts in game time}, ... }
function G.renew(p, i, world, real)
  local e, last = GMH_GOOD[i], G.mem[i]
  local passed = last and math.max(world - last[1], real - last[2]) / e[2] or 1
  if passed < 0.4 then return end                    -- given not long ago: leave it alone, its picture would blink
  local n = p.soul:RemoveAllBuffsByGuid(e[1])
  if n == 0 and last and passed >= 0.9 then n = 1 end
  for _ = 1, n do p.soul:AddBuff(e[1]) end
  G.mem[i] = n > 0 and { world, real } or nil
end
function G.good(p, on)
  if not on then G.mem = {}; return end
  local world, real, turns = Calendar.GetWorldTime(), System.GetCurrTime(), 18
  for i, e in ipairs(GMH_GOOD) do
    local every = e[2] < 60 and 3 or turns           -- short ones more often
    if (G.tick + i) % every == 0 then G.renew(p, i, world, real) end
  end
end

function G.clean(p)
  if G.tick % 3 ~= 0 then return end
  p.actor:WashDirtAndBlood(1)
  p.actor:WashItems(1)
end

-- hardcore mode: compass with names and far quests, and your own place on the map
function G.compass(on)
  if on then UIAction.CallFunction("hud", -1, "SetGameMode", 0)
  elseif G.hascompass then UIAction.CallFunction("hud", -1, "SetGameMode", System.GetCVar("wh_pl_GameMode")) end
end
function G.showme(moving)
  if not G.map or not hero() then return end
  local at, look = player:GetWorldPos(), player:GetWorldDir()
  UIAction.CallFunction("ApseMap", -1, "SetPlayer", at.x, at.y, math.deg(math.atan2(look.x, look.y)), "")
  -- this runs after every movement of the map, also his own with the mouse: put him in the middle only while it opens
  if G.mapnew then UIAction.CallFunction("ApseMap", -1, "CenterMapOnPlayer") end
  if not moving then G.mapnew = false end
end

-- Stolen items become yours. The game has no function for it and keeps the mark of the theft on that very piece, also when it is moved or given
-- back. So the piece is exchanged for the same one that is yours: same kind, number, grade and condition. Left alone: quest items, things
-- without an owner that the game does not call "poached" (also quest items), and masterworks: a new piece is never better than grade III.
function G.exchange(p, id, it)
  local bag, had, known = p.inventory, p.inventory:GetCountOfClass(it.class), {}
  local check = (it.health or 1) > 0.6 and not G.same[it.class]                 -- up to 0.6 = grade III
  if check then for _, i in pairs(bag:GetInventoryTable() or {}) do known[tostring(i)] = true end end
  bag:CreateItem(it.class, it.health or 1, it.amount or 1)
  if check then
    for _, i in pairs(bag:GetInventoryTable() or {}) do
      local new = not known[tostring(i)] and ItemManager.GetItem(i)
      if new and new.class == it.class and new.health < it.health - 0.01 then
        ItemManager.RemoveItem(i); G.left[tostring(id)] = true
        return
      end
    end
    G.same[it.class] = true
  end
  ItemManager.RemoveItem(id)
  local missing = had - bag:GetCountOfClass(it.class)
  if missing > 0 then bag:CreateItem(it.class, it.health or 1, missing) end
end
function G.own(p)
  local count = p.inventory:GetCount()                              -- the whole bag: when something came in or went out, and every 5 seconds
  G.round = (G.round or 0) + 1
  if count == G.bag and G.round < 5 then return end
  G.bag, G.round = count, 0
  local me, theirs = p.soul:GetId(), {}
  for _, id in pairs(p.inventory:GetInventoryTable() or {}) do if ItemManager.GetItemOwner(id) ~= me then theirs[#theirs + 1] = id end end
  for _, id in ipairs(theirs) do
    local it = not G.left[tostring(id)] and ItemManager.GetItem(id)
    if it then
      local owner, class = tostring(ItemManager.GetItemOwner(id)), string.lower(tostring(it.class))
      local nobody = not string.find(owner, "[1-9A-Fa-f]%x*$") or string.find(owner, " 0+$")
      if class ~= MONEY and not GMH_QUEST[class] and (not nobody or GMH_POACHED[class]) then G.exchange(p, id, it) else G.left[tostring(id)] = true end
    end
  end
end
G.same, G.left = {}, {}

function G.apply()
  local p = hero()
  if not p then return end
  local w = G.want
  for _, n in ipairs(PLAIN) do if w[n] then hold(n, p, n) else drop(n) end end
  if w.easy_lock then                                              -- the skill Master Thief sets the same value: ours has to come after it
    for _ = 1, 10 do if (p.soul:GetDerivedStat("lio") or 2) >= 2 then break end p.soul:AddBuff(buffid("easy_lock")) end
  end
  for _, n in ipairs(STEP) do if w[n] then hold(n, p, n, w[n]) else drop(n) end end
  local reload = w.fast_reload and try("crossbow", G.crossbow, p)
  if reload then hold("fast_reload", p, "fast_reload", reload) else drop("fast_reload") end
  if w.points ~= G.haspoints then try("points", G.points, w.points); G.haspoints = w.points end
  if w.inf_health or w.god then state(p, "health", 1000) end
  if w.inf_stamina then state(p, "stamina", 1000) end
  if w.inf_energy then state(p, "exhaust", 100) end
  if w.inf_food then state(p, "hunger", 100) end
  if w.no_injuries then for _, id in ipairs(INJURIES) do try("injury", function() p.soul:RemoveAllBuffsByGuid(id) end) end end
  if w.horse_stamina or w.horse_sprint then
    local h = horse()
    if h then
      if w.horse_stamina then hold("horse_stamina", h, "horse_stamina"); state(h, "stamina", 1000) else drop("horse_stamina") end
      if w.horse_sprint then hold("horse_sprint", h, "horse_sprint") else drop("horse_sprint") end
    end
  else drop("horse_stamina"); drop("horse_sprint") end
  if w.enemy_tired then try("enemies", near, 25, function(e) if e.soul:IsInCombatMode() then state(e, "stamina", 0) end end) end
  need = { wh_actor_JumpHeight = w.jump, t_Scale = w.game_speed }
  for key, list in pairs(SETTINGS) do if w[key] then for name, value in pairs(list) do need[name] = value end end end
  try("settings", settle)
  if w.reticle and not G.dotgen then G.dotgen = {}; G.dot(G.dotgen) elseif not w.reticle then G.dotgen = nil; try("dot", G.showdot) end
  try("lock perk", G.hidden, "lock", w.easy_lock)
  try("pick perk", G.hidden, "pick", w.easy_pick)
  try("smithing", G.hidden, "smith_perfect", w.smith_perfect or w.smith_skip)
  local fast = w.smith_fast and not w.smith_skip and try("smithing", G.faster, w.smith_fast)
  if not fast then G.stroke = nil end
  for i = 1, #GMH_SMITH do try("smithing", G.hidden, "smith_fast_" .. i, i == fast) end
  try("smithing", G.hidden, "smith_skip", w.smith_skip)
  try("fixed values", G.fixed, p, w)
  try("good effects", G.good, p, w.good)
  if w.no_dirt then try("clean", G.clean, p) end
  if w.own_stolen then try("stolen", G.own, p) else G.bag = nil end
  if w.hc_compass ~= G.hascompass then try("compass", G.compass, w.hc_compass); G.hascompass = w.hc_compass end
  G.map = w.hc_map
  if w.freeze_time or w.time_speed then
    if not G.ratio then G.ratio = Calendar.GetWorldTimeRatio() end
    local r = w.freeze_time and 0 or G.ratio * w.time_speed
    if Calendar.GetWorldTimeRatio() ~= r then Calendar.SetWorldTimeRatio(r) end
  elseif G.ratio then Calendar.SetWorldTimeRatio(G.ratio); G.ratio = nil end
end

-- One-time actions ---------------------------------------------------------
G.act = {}
function G.act.money(v)
  local have = player.inventory:GetCountOfClass(MONEY)
  local want = math.max(0, math.floor(v * 10 + 0.5))
  if want > have then player.inventory:CreateItem(MONEY, 1, want - have)
  elseif want < have then player.inventory:DeleteItemOfClass(MONEY, have - want) end
  return player.inventory:GetCountOfClass(MONEY)
end

-- saves the way sleeping does, no Saviour Schnapps needed
function G.act.nighthawk()
  for _, id in ipairs(GMH_NIGHT) do player.soul:RemoveAllBuffsByGuid(id) end
  for i in pairs(G.mem) do for _, id in ipairs(GMH_NIGHT) do if GMH_GOOD[i][1] == id then G.mem[i] = nil; break end end end
  return "ok"
end

function G.act.save() Game.SaveGameViaResting(); return "ok" end
-- sets the amount of the stack in the inventory whose name fits best (names as in the game's files, for example herb_dried_marigold)
function G.act.item(v, name)
  name = string.lower(name or "")
  if name == "" then return "no name" end
  local class, title
  for _, id in pairs(player.inventory:GetInventoryTable() or {}) do
    local it = ItemManager.GetItem(id)
    local t = it and ItemManager.GetItemName(it.class)
    if t and it.class ~= MONEY and string.find(string.lower(t), name, 1, true) and (not title or #t < #title) then class, title = it.class, t end
  end
  if not class then return "not found" end
  local have, want = player.inventory:GetCountOfClass(class), math.max(1, math.floor(v))
  if want > have then player.inventory:CreateItem(class, 1, want - have)
  elseif want < have then player.inventory:DeleteItemOfClass(class, have - want) end
  return title .. " " .. tostring(player.inventory:GetCountOfClass(class))
end

-- Commands from state.cfg ----------------------------------------------------
function G.cmd(line)
  local a = {}
  for x in string.gmatch(tostring(line or ""), "%S+") do a[#a + 1] = x end
  if a[1] == "begin" then
    G.next = {}
    if G.stale == nil then G.stale = a[2] or "" end   -- what the file held at game start: ignored, so every start begins with all cheats off
    G.old = (a[2] or "") == G.stale
  elseif G.old then return
  elseif a[1] == "set" then G.next[a[2] or "?"] = tonumber(a[3]) or 1
  elseif a[1] == "do" then
    if a[2] and not G.done[a[2]] and hero() then
      G.done[a[2]] = true
      if G.act[a[3]] then
        local r = try("action " .. a[3] .. " " .. a[2], G.act[a[3]], tonumber(a[4]) or 0, a[5])
        say("done " .. a[2] .. " " .. a[3] .. " " .. tostring(r))
      end
    end
  elseif a[1] == "end" then
    G.want = G.next; G.tick = G.tick + 1
    try("apply", G.apply)
  end
end
System.AddCCommand("gmh", "GMH.cmd(%line)", "Game Mod Helper")

function G.loop(gen)
  if gen ~= G.gen then return end
  Script.SetTimer(1000, function() G.loop(gen) end)
  if hero() then System.ExecuteCommand(FILE) end
end
function G.start()
  G.gen = G.gen + 1; G.active = {}; G.mem = {}; G.floor = {}; G.haveperk = {}; G.stroke = nil; G.bag = nil; G.same = {}; G.left = {}; G.showdot(); G.dotgen = nil; G.hascompass = nil
  G.haspoints = false   -- so the first round also removes a perk of ours that came with a save
  say("ready " .. G.version)
  G.loop(G.gen)
end
function G:onStart() G.start() end
function G:onMenu() G.showdot() end
try("listener", function() UIAction.RegisterEventSystemListener(GMH, "System", "OnGameplayStarted", "onStart") end)
try("end listener", function() UIAction.RegisterEventSystemListener(GMH, "System", "OnGameplayEnded", "onMenu") end)
try("menu listener", function() UIAction.RegisterElementListener(GMH, "Menu", -1, "OnUpdatingChanged", "onMenu") end)
function G:onMap(element, id, event, a) try("map", G.showme, a and a[0]) end
function G:onMapNew() G.mapnew = true end
for _, e in ipairs({ "OnShow", "OnUnload" }) do try("map opens", function() UIAction.RegisterElementListener(GMH, "ApseMap", -1, e, "onMapNew") end) end
try("map listener", function() UIAction.RegisterElementListener(GMH, "ApseMap", -1, "OnUpdatingChanged", "onMap") end)
say("loaded " .. G.version)
System.ExecuteCommand(FILE)   -- see G.stale
