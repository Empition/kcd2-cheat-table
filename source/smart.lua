-- SMART PART, the same text for every one of our tables. Used when the program has real question windows for tables
-- (Cheat Engine, and our extended version of the free one); elsewhere the table works as before.
if not gmh.plain() then
  local TITLE = "Game Mod Helper"
  function gmh.say(text) messageDialog(TITLE, text, mtInformation, mbOK) end
  -- something is missing: say why once, in plain words, and take the tick away again
  function gmh.stop(rec)
    gmh.on, gmh.jobs = {}, {}
    if gmh.told then gmh.told = nil else gmh.say(gmh.why or gmh.first) end
    gmh.untick(rec or gmh.rec)
  end
  local question = gmh.question
  function gmh.question(text, yes) question((text:gsub("/proc/%d+/cwd/[%./]*", "the game's folder: ")), yes); gmh.told = true end
  function gmh.off(name)
    if gmh.on[name] == nil then return end                   -- it never got to the game: nothing to switch off
    if gmh.folder() then gmh.on[name] = nil; gmh.write() end
  end
  -- typed or chosen answer -> use(number). Cancel is quiet, a wrong answer is explained
  local function take(answer, low, rec, use)
    local n = gmh.number(answer, low)
    if n then return use(n) end
    if answer and answer ~= "" then gmh.say("\"" .. answer .. "\" is not a number that works here. Nothing was changed.") end
    gmh.untick(rec)
  end
  function gmh.ask(title, default, low, rec, use)
    if not gmh.folder() then return gmh.stop(rec) end
    take(inputQuery(TITLE, title, tostring(default)), low, rec, use)
  end
  function gmh.askset(name, title, default, rec)
    if not gmh.folder() then return gmh.stop(rec) end
    local list = (createStringList or createStringlist)()
    list.add(tostring(default) .. "  (suggested)")
    for _, v in ipairs(gmh.choices(title)) do if v ~= default then list.add(tostring(v)) end end
    local _, answer = showSelectionList(TITLE, title .. "\nChoose one, or type your own number below.", list, true)
    if list.destroy then list.destroy() end
    take(answer and answer:gsub("%s*%(suggested%)", "") or nil, nil, rec, function(n) gmh.set(name, n) end)
  end
  -- values to choose from. A title can say what is possible: "Possible: 15, 20, 25" or "Possible: 0.5 to 5"
  function gmh.choices(title)
    local own = title:match("Possible: ([%d%., ]+)$")
    local out = {}
    if own and own:find(",") then for v in own:gmatch("[%d%.]+") do out[#out + 1] = tonumber(v) end return out end
    local list = {1.5, 2, 3, 5, 10, 100}
    if title:find("Increase", 1, true) then list = {25, 50, 100, 200, 500}
    elseif title:find("%", 1, true) then list = {10, 25, 50, 75}
    elseif title:find("weight", 1, true) then list = {500, 1000, 5000, 100000}
    elseif title:find("ime pass", 1, true) then list = {0.1, 0.5, 2, 5, 10, 50}
    elseif title:find("Game speed", 1, true) then list = {0.25, 0.5, 0.75, 1.5, 2}
    elseif title:find("ovement speed", 1, true) or title:find("Jump", 1, true) then list = {1.25, 1.5, 2, 3} end
    local low, high = title:match("Possible: ([%d%.]+) to ([%d%.]+)")
    for _, v in ipairs(list) do if v >= (tonumber(low) or 0) and v <= (tonumber(high) or 1e9) then out[#out + 1] = v end end
    return out
  end
  -- The game was closed: take all ticks away, so that a tick always means "on in the game".
  -- The first cheat of a session: make sure the game script really answers.
  local watch = createTimer(nil, false)
  watch.Interval = 2000
  watch.OnTimer = function()
    if not gmh.path then return end
    local alive = getOpenedProcessID() == gmh.pid
    if alive and getOperatingSystem() ~= 0 then
      local f = io.open("/proc/" .. gmh.pid .. "/stat", "r")
      local state = f and f:read("*a"):match("%) (%a)")
      if f then f:close() end
      alive = state ~= nil and state ~= "Z" and state ~= "X"
    end
    if not alive then gmh.on, gmh.jobs, gmh.path, gmh.pid = {}, {}, nil, nil; gmh.untickall(); return end
    if gmh.status and gmh.answered ~= gmh.pid and next(gmh.on) then
      gmh.waited = (gmh.waited or 0) + 1
      local beat = gmh.status("beat")                       -- must count up: an old file is no answer
      if beat and gmh.beat and beat ~= gmh.beat then gmh.answered, gmh.waited, gmh.beat = gmh.pid, 0, nil
      elseif gmh.waited < 10 then gmh.beat = beat
      else
        gmh.answered, gmh.waited, gmh.beat = gmh.pid, 0, nil
        gmh.say("The game does not answer. Is Cyber Engine Tweaks running? Restart the game, then try again.")
      end
    end
  end
  watch.Enabled = true
end
