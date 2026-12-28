-- Game Mod Helper: cheats for Kingdom Come: Deliverance II (single player)
-- The Cheat Engine table writes state.cfg; this script lets the game read it once a second.
GMH = { version = "0.1.0", want = {}, next = {}, active = {}, done = {}, gen = 0, tick = 0 }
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
  "durability", "no_noise", "no_consp", "no_vis", "dice", "one_hit", "inf_stat_xp", "inf_skill_xp", "max_rep" }
local STEP = { "stat_xp_x", "skill_xp_x", "rep_x", "dmg_x", "speed_x", "enemy_dmg", "less_dmg", "more_stamina", "more_weight" }

-- Game settings that are put back when the entry is switched off
local CV = { jump = { "wh_actor_JumpHeight" }, game_speed = { "t_Scale" } }
local old = {}
local function cvar(key, name, value)
  if old[key] == nil then old[key] = System.GetCVar(name) end
  if tostring(System.GetCVar(name)) ~= tostring(value) then System.SetCVar(name, value) end
end
local function cvarback(key, name)
  if old[key] ~= nil then System.SetCVar(name, old[key]); old[key] = nil end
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

function G.apply()
  local p = hero()
  if not p then return end
  local w = G.want
  for _, n in ipairs(PLAIN) do if w[n] then hold(n, p, n) else drop(n) end end
  for _, n in ipairs(STEP) do if w[n] then hold(n, p, n, w[n]) else drop(n) end end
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
  for key, c in pairs(CV) do if w[key] then cvar(key, c[1], c[2] or w[key]) else cvarback(key, c[1]) end end
  if w.freeze_time or w.time_speed then
    if not old.ratio then old.ratio = Calendar.GetWorldTimeRatio() end
    local r = w.freeze_time and 0 or old.ratio * w.time_speed
    if Calendar.GetWorldTimeRatio() ~= r then Calendar.SetWorldTimeRatio(r) end
  elseif old.ratio then Calendar.SetWorldTimeRatio(old.ratio); old.ratio = nil end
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
  G.gen = G.gen + 1; G.active = {}; old = {}
  G.haspoints = false   -- so the first round also removes a perk of ours that came with a save
  say("ready " .. G.version)
  G.loop(G.gen)
end
function G:onStart() G.start() end
try("listener", function() UIAction.RegisterEventSystemListener(GMH, "System", "OnGameplayStarted", "onStart") end)
say("loaded " .. G.version)
System.ExecuteCommand(FILE)   -- see G.stale
