#!/usr/bin/env python3
"""Makes KCD2-GameModHelper.CT: builds the mod, then puts it into the table."""
import subprocess,sys,os,re,xml.sax.saxutils as x
# make_table.py FOLDER            the published table
# make_table.py FOLDER --test a   test version A: with smart.lua, the part that all our tables share
H=os.path.dirname(os.path.abspath(__file__)); O=sys.argv[1]; test=''
if '--test' in sys.argv: i=sys.argv.index('--test'); test=sys.argv[i+1]; del sys.argv[i:i+2]
subprocess.check_call([sys.executable,H+'/build.py',O+'/game_mod_helper']+sys.argv[2:])
man=open(O+'/game_mod_helper/mod.manifest').read(); pak=open(O+'/game_mod_helper/Data/game_mod_helper.pak','rb').read().hex(); skills=open(O+'/game_mod_helper/skills.pak','rb').read().hex(); os.remove(O+'/game_mod_helper/skills.pak')
b='bool'
G=[('Player',[('god','God mode / ignore hits'),('inf_health','Infinite health'),('inf_stamina','Infinite stamina'),('inf_energy','Infinite energy'),('fix_energy','Fix energy (does not go down, can go up)'),
 ('inf_food','Infinite nourishment'),('fix_food','Fix nourishment (does not go down, can go up)'),
 ('no_injuries','No injuries (not before the quest part "stop the bleeding" is done)'),('no_fall','No fall damage'),('zero_weight','Zero weight'),('horse_stamina','Horse: infinite stamina'),('horse_sprint','Horse: infinite sprint')]),
('Inventory',[('money!','Edit money (groschen), set to',1000),('item!','Edit item amount',100),('durability','Items do not wear out'),('no_spoil','Food does not spoil'),('no_dirt','Always clean'),('own_stolen','Stolen items become yours')]),
('Potions and good effects',[('good','All good effects last forever (potions, perfume, bath house, food, beds, skills)'),('nighthawk!','Remove the Nighthawk effect once (key: number pad 0)',None)]),
('Lockpicking and pickpocketing',[('easy_lock','Easy lockpicking'),('easy_pick','Easy pickpocketing')]),
('Speech',[('speech','Win speech checks')]),
('Smithing',[('smith_perfect','Perfect smithing'),('smith_fast','Faster smithing (NOT during the smithing tutorial)',3,'1 to 10'),('smith_skip','Skip smithing (NOT during the smithing tutorial)')]),
('Bow and crossbow',[('fast_reload','Crossbow: reload in 1 to 2 seconds'),('reticle','Reticle for weapons, none with empty hands (draw the weapon again)')]),
('Hardcore mode like normal mode',[('hc_map','Show your own position on the map'),('hc_compass','Compass with directions and far quests')]),
('Skills',[('skills+','Allow skills that exclude each other (then restart the game)'),('skills-','Forbid them again (then restart the game)')]),
('Stats',[('inf_stat_xp','Infinite stat XP (at the next XP you gain)'),('stat_xp_x','Stat XP multiplier',2,'1.5 to 100'),('inf_skill_xp','Infinite skill and combat XP (at the next XP you gain)'),('skill_xp_x','Skill and combat XP multiplier',2,'1.5 to 100'),
 ('points','Skill points, total per skill (normal is 5 to 13)',20,'15, 20, 25, 30, 40, 50'),
 ('max_rep','Max reputation (at the next gain)'),('rep_x','Reputation multiplier',2,'1.5 to 100'),('no_noise','Zero noise'),('no_consp','Zero conspicuousness'),('no_vis','Zero visibility')]),
('Enemies',[('enemy_tired','Empty enemy stamina'),('one_hit','Super damage / one-hit kills'),('dmg_x','Damage multiplier',2,'1.5 to 100')]),
('Game',[('save!','Save now, without Saviour Schnapps',None),('dice','Always win dice game (lucky throws)'),('freeze_time','Freeze daytime'),('time_speed','Time pass speed (1 = normal)',2,'0.1 to 100'),('game_speed','Game speed (1 = normal)',1.5,'0.1 to 5'),
 ('speed_x','Movement speed (1 = normal)',1.5,'0.5 to 5'),('jump','Jump height (1 = normal)',2,'1 to 10')]),
('Challenge',[('enemy_dmg','Increase enemy damage, %',50,'25 to 500'),('less_dmg','Decrease my damage, %',50,'10 to 90'),('more_stamina','Increase stamina consumption, %',50,'25 to 500'),('more_weight','Increase weight, %',50,'25 to 500')]),
('Achievements',[('MeatsConsumed=','Lent: eating meat does not count'),('AnimalsKilled=','Lent: killing animals does not count')])]
script=r'''
-- Game Mod Helper table for Kingdom Come: Deliverance II. Single player only.
-- Free for everyone, not to be sold. Windows and Linux.
-- It changes no file of the game. It adds a small mod folder and writes your choices to a file that the mod reads.
-- Only the two "Lent" entries change something in the game's memory: one counter each.
gmh = {on = {}, jobs = {}, n = 0, first = "Choose KingdomCome.exe first (computer icon, top left)."}
local VERSION = "0.2.0"
local MANIFEST, PAK, SKILLS
function gmh.folder()
  if gmh.asking then return nil end
  local pid = getOpenedProcessID()
  if gmh.pid == pid and gmh.path then return gmh.path end
  gmh.why = nil
  gmh.pid, gmh.path, gmh.on, gmh.jobs = pid, nil, {}, {}
  if not pid or pid == 0 then return nil end
  if gmh.fresh == pid then gmh.why = "Restart the game first, then choose KingdomCome.exe again."; return nil end
  local bases, windows = {}, getOperatingSystem() == 0       -- the game folder (the one with "Data" in it)
  if windows then
    for _, m in ipairs(enumModules(pid) or {}) do
      if m.Name:lower() == "kingdomcome.exe" then bases[1] = m.PathToFile:gsub("\\", "/"):match("^(.*/)[^/]+/[^/]+/[^/]+$") end
    end
  else
    for i, p in ipairs({"", "../../", "../"}) do bases[i] = "/proc/" .. pid .. "/cwd/" .. p end
  end
  for _, base in ipairs(bases) do
    local f = io.open(base .. "Data/Scripts.pak", "rb")
    if f then f:close(); return gmh.install(base .. "Mods/game_mod_helper/", windows) end
  end
  gmh.why = "This is not Kingdom Come: Deliverance II. Choose KingdomCome.exe."
end
local function put(name, text)
  local f = io.open(name, "wb")
  if not f then error("Could not write to " .. name) end
  f:write(text); f:close()
end
-- When Mods/mod_order.txt exists (Vortex makes one), the game loads only the mods that it names. Returns its new text when we are missing
local function order(path)
  local f = io.open((path:gsub("game_mod_helper/$", "mod_order.txt")), "rb")
  if not f then return nil end
  local text = f:read("*a"); f:close()
  for line in text:gmatch("[^\r\n]+") do if line:match("^%s*(.-)%s*$") == "game_mod_helper" then return nil end end
  if text ~= "" and not text:find("\n$") then text = text .. "\n" end
  return text .. "game_mod_helper\n"
end
-- is version a newer than version b?
local function newer(a, b)
  local x, y = a:gmatch("%d+"), b:gmatch("%d+")
  for _ = 1, 4 do local m, n = tonumber(x() or 0), tonumber(y() or 0); if m ~= n then return m > n end end
  return false
end
-- adds our small mod to the game's Mods folder, only after you said yes
function gmh.install(path, windows)
  local f = io.open(path .. "mod.manifest", "rb")
  local old = f and f:read("*a"):match("<version>([%d%.]+)</version>")
  if f then f:close() end
  if old and newer(old, VERSION) then   -- an old table never replaces a newer mod
    gmh.why = "This table (" .. VERSION .. ") is older than our mod in the game (" .. old .. "). Please open the newest table:\ngithub.com/Empition/kcd2-cheat-table"
    return nil
  end
  local list = order(path)
  if old ~= VERSION or list then
    local ask = not old and "Install our small game mod now?" or old ~= VERSION and ("Replace our mod " .. old .. " by " .. VERSION .. "?")
      or "The game does not load our mod, because it is missing in the list Mods/mod_order.txt. Add it now?"
    gmh.why = "Without the mod the cheats cannot work."
    gmh.question(ask .. "\n\nIt goes to:\n" .. path, function()
      if windows then runCommand("cmd.exe", {"/c", "mkdir", ((path .. "Data"):gsub("/", "\\"))}) else os.execute('mkdir -p "' .. path .. 'Data"') end
      put(path .. "mod.manifest", MANIFEST)
      put(path .. "Data/game_mod_helper.pak", (PAK:gsub("%x%x", function(h) return string.char(tonumber(h, 16)) end)))
      put(path .. "state.cfg", "gmh begin\ngmh end\n")
      if list then put((path:gsub("game_mod_helper/$", "mod_order.txt")), list) end
      gmh.fresh = getOpenedProcessID(); gmh.why = "Restart the game first, then choose KingdomCome.exe again."
      return "Done. Please restart the game once, then the cheats work."
    end)
    return nil
  end
  gmh.path = path
  return path
end
function gmh.write()
  local path = gmh.folder()
  if not path then return gmh.stop() end
  gmh.count = (gmh.count or 0) + 1                         -- a new number each time: the mod ignores what was there at game start
  local t = {"gmh begin " .. os.time() .. "_" .. gmh.count}
  for k, v in pairs(gmh.on) do t[#t + 1] = "gmh set " .. k .. " " .. v end
  for _, j in ipairs(gmh.jobs) do t[#t + 1] = j end
  t[#t + 1] = "gmh end\n"
  put(path .. "state.cfg", table.concat(t, "\n"))
end
-- The free Cheat Engine for Linux (wleeaf) has no question window for tables, it answers by itself. There the table shows its own window.
function gmh.plain()
  if gmh.own == nil then
    gmh.own = false
    if getOperatingSystem() ~= 0 then
      local ok, f = pcall(createForm, false)
      if ok and f then gmh.own = f.ModalResult == nil; f:destroy() end
    end
  end
  return gmh.own
end
-- own window: text, a field for the answer (when value is given), OK and Cancel. done(answer) or done(nil)
function gmh.window(text, value, done, yes)
  if gmh.win then gmh.win.finish(nil) end
  local f = createForm(false); f.Caption = "Game Mod Helper"
  local w = {form = f}; gmh.win = w
  w.label = createLabel(f); w.label.Caption = text
  if value then w.edit = createEdit(f); w.edit.Text = tostring(value) end
  function w.finish(answer)
    if w.over then return end
    w.over = true; gmh.win = nil
    pcall(function() f:hide(); f:destroy() end)
    if done then
      local ok, why = pcall(done, answer)
      if not ok then gmh.window(tostring(why):gsub("^.-:%d+: ", ""), nil, nil) end
    end
  end
  w.ok = createButton(f); w.ok.Caption = yes or "OK"
  w.ok.OnClick = function() w.finish(w.edit and w.edit.Text or "yes") end
  if done then w.no = createButton(f); w.no.Caption = "Cancel"; w.no.OnClick = function() w.finish(nil) end end
  f.OnClose = function() w.finish(nil) end
  f.Width = 460; f.Height = 150
  local function place()                                    -- in the middle of the Cheat Engine window, not on another screen
    local m = getMainForm()
    f.Left = m.Left + math.floor((m.Width - 460) / 2); f.Top = m.Top + math.floor(m.Height / 3)
  end
  pcall(place); f:show(); if not pcall(place) then f:centerScreen() end
end
-- the line of the table: some versions do not tell it to the script, then it is found by its text
function gmh.line(rec, text)
  if rec then return rec end
  for _, find in ipairs({function() return getMemoryRecordByDescription(text) end, function() return getAddressList():getMemoryRecordByDescription(text) end}) do
    local ok, r = pcall(find); if ok and r then return r end
  end
end
function gmh.untick(rec)
  if not rec then return end
  local t = createTimer(nil, false); t.Interval = 700; t.OnTimer = function(s) s:destroy(); rec.Active = false end; t.Enabled = true
end
function gmh.number(a, low)
  a = a and tonumber((tostring(a):gsub(",", ".")))
  if not a or a < (low or 1e-9) then return nil end
  return a
end
-- asks for a number, then runs use(number). Cancel or a wrong number: nothing happens and the line is unticked
function gmh.ask(title, default, low, rec, use)
  if not gmh.folder() then return gmh.stop() end
  if gmh.plain() then
    gmh.window(title .. "\nFor example: " .. default, "", function(a)
      local n = gmh.number(a, low)
      if n then use(n) else gmh.untick(rec); if a then error("Please type a number. Nothing was changed.") end end
    end)
  else
    local n = gmh.number(inputQuery("Game Mod Helper", title, tostring(default)), low)
    if not n then error("nothing was changed") end
    use(n)
  end
end
function gmh.askset(name, title, default, rec) gmh.ask(title, default, nil, rec, function(n) gmh.set(name, n) end) end
function gmh.askonce(name, title, default, rec) gmh.ask(title, default, 0, rec, function(n) gmh.once(name, n, rec) end) end
-- no game or no game script: say why. While our own question is open, just wait for the answer
function gmh.stop() if not gmh.asking then error(gmh.why or gmh.first) end end
function gmh.untickall()
  pcall(function() local l = getAddressList(); for i = 0, l:getCount() - 1 do local r = l:getMemoryRecord(i); if r.Active then r.Active = false end end end)
end
-- "Install?" question. yes() installs and returns the closing text
function gmh.question(text, yes)
  if gmh.plain() then
    gmh.asking = true
    gmh.window(text, nil, function(a)
      gmh.untickall(); gmh.asking = nil
      if a then gmh.window(yes(), nil, nil) end
    end, "Yes, install")
  elseif messageDialog("Game Mod Helper", text, mtConfirmation, mbYes, mbNo) == mrYes then
    messageDialog("Game Mod Helper", yes(), mtInformation, mbOK)
  end
end
local function bytes(hex) return (hex:gsub("%x%x", function(h) return string.char(tonumber(h, 16)) end)) end
-- a small extra file of our mod without the game's list of skills that exclude each other. The game reads it only at its start
function gmh.skills(allow, rec)
  local path = gmh.folder()
  if not path then return gmh.stop() end
  local file = path .. "Data/game_mod_helper_skills.pak"
  if allow then put(file, bytes(SKILLS)) else os.remove(file) end
  gmh.untick(rec)
  local text = allow and "Done. Restart the game, then you can learn both skills of every pair." or "Done. After a restart the game's normal rule counts again. Skills that you already have stay."
  if gmh.plain() then gmh.window(text, nil, nil) else messageDialog("Game Mod Helper", text, mtInformation, mbOK) end
end
function gmh.set(name, value) gmh.folder(); gmh.on[name] = value; gmh.write() end
function gmh.off(name) if gmh.folder() then gmh.on[name] = nil; gmh.write() end end
function gmh.once(name, value, rec, text)
  gmh.folder(); gmh.n = gmh.n + 1
  if #gmh.jobs > 4 then table.remove(gmh.jobs, 1) end
  gmh.jobs[#gmh.jobs + 1] = string.format("gmh do %d_%d %s %d %s", os.time(), gmh.n, name, math.floor(value), text or "")
  gmh.write()
  gmh.untick(rec)
end
function gmh.item(rec)
  local title = "Part of the item's name in the game's files, for example: dried_marigold"
  local function amount(name)
    name = name and name:lower():gsub("[^%w_]", "_")
    if not name or name == "" then gmh.untick(rec); if gmh.say then return end; error("Nothing was changed.") end
    gmh.ask("New amount of " .. name, 100, 1, rec, function(n) gmh.once("item", n, rec, name) end)
  end
  if not gmh.folder() then return gmh.stop() end
  if gmh.plain() then gmh.window(title, "", function(a) if a then amount(a) else gmh.untick(rec) end end) else amount(inputQuery("Game Mod Helper", title, "")) end
end
@HOLD@@SMART@MANIFEST = [==[@M@]==]
PAK = "@P@"
SKILLS = "@S@"
'''.replace('@HOLD@',open(H+'/hold.lua').read()).replace('@SMART@',open(H+'/smart.lua').read() if test else '').replace('@M@',man).replace('@P@',pak).replace('@S@',skills)
n=0
KEYS={'nighthawk!':96}                                  # number pad 0
def entry(t,on,off,key=None):
    global n; n+=1
    if test: on="gmh.rec = gmh.line(memrec, [=[%s]=])\n%s"%(t,on)
    return f'<CheatEntry><ID>{n}</ID><Description>{x.escape(chr(34)+t+chr(34))}</Description><VariableType>Auto Assembler Script</VariableType><AssemblerScript>'+x.escape("{$lua}\nif syntaxcheck then return end\n[ENABLE]\n%s\n[DISABLE]\n%s\n"%(on,off))+'</AssemblerScript>'+(f'<Hotkeys><Hotkey><Action>Toggle Activation</Action><Keys><Key>{key}</Key></Keys><ID>0</ID></Hotkey></Hotkeys>' if key else '')+'</CheatEntry>\n'
out='';cnt=0
for g,L in G:
    inner=''
    for e in L:
        k,t=e[0],e[1].replace('"',"'"); cnt+=1
        if k[:-1]=='skills': inner+=entry(t,"gmh.skills(%s, gmh.line(memrec, '%s'))"%('true' if k[-1]=='+' else 'false',t),'')
        elif k=='item!': inner+=entry(t,"gmh.item(gmh.line(memrec, '%s'))"%t,'')
        elif k.endswith('='): inner+=entry(t,f"gmh.hold('{k[:-1]}', gmh.line(memrec, '{t}'))",f"gmh.letgo('{k[:-1]}')")
        elif k.endswith('!'): inner+=entry(t,("gmh.once('%s', 1, gmh.line(memrec, '%s'))"%(k[:-1],t) if e[2] is None else "gmh.askonce('%s', '%s', %s, gmh.line(memrec, '%s'))"%(k[:-1],t,e[2],t)),'',KEYS.get(k))
        elif len(e)==2: inner+=entry(t,f"gmh.set('{k}', 1)",f"gmh.off('{k}')")
        else: inner+=entry(t,f"gmh.askset('{k}', '{t}. Possible: {e[3]}', {e[2]}, gmh.line(memrec, '{t}'))",f"gmh.off('{k}')")
    n+=1
    out+=f'<CheatEntry><ID>{n}</ID><Description>"{g}"</Description><Options moHideChildren="0"/><GroupHeader>1</GroupHeader><CheatEntries>\n{inner}</CheatEntries></CheatEntry>\n'
open(O+('/KCD2-TEST-%s.CT'%test.upper() if test else '/KCD2-GameModHelper.CT'),'w').write('<?xml version="1.0" encoding="utf-8"?>\n<CheatTable CheatEngineTableVersion="45">\n<CheatEntries>\n'+out+'</CheatEntries>\n<UserdefinedSymbols/>\n<LuaScript>'+x.escape(script)+'</LuaScript>\n</CheatTable>\n')
open(O+'/script.lua','w').write(script); print(cnt,'entries')
