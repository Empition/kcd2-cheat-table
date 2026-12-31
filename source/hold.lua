-- Keeps a counter of the game as it is, for the achievement "Lent". These two entries do not need the game mod: they read and write
-- the counter in the game's memory. The counter never goes down by this, it only does not go up.
gmh.held = {}
-- The game has one list with all statistics, each with its name. Looks for the pointer to that list among the game's own data
function gmh.counters()
  local pid = getOpenedProcessID()
  if gmh.lpid == pid and gmh.slot then return gmh.slot end
  gmh.lpid, gmh.slot = pid, nil
  if not pid or pid == 0 then return nil end
  local ok, base = pcall(getAddress, "WHGame.dll")
  if not ok or not base or base == 0 then return nil end
  local head = base + (readInteger(base + 0x3C) or 0)
  local count, opt = readBytes(head + 6, 2, true), readBytes(head + 20, 2, true)
  if not count or not opt then return nil end
  local first, size = nil, (readInteger(head + 80) or 0)          -- size of the whole file in memory
  for i = 0, count[1] - 1 do
    local s = head + 24 + opt[1] + opt[2] * 256 + i * 40
    if readString(s, 8) == ".data" then
      first = base + readInteger(s + 12)
      local bytes = readInteger(s + 8)
      for at = (bytes - 1) // 0x10000 * 0x10000, 0, -0x10000 do    -- from the end: it is found sooner there
        local n = math.min(0x10000, bytes - at)
        local b = readBytes(first + at, n, true) or {}
        for k = 1, #b - 7, 8 do
          if b[k + 7] == 0 and b[k + 6] == 0 and b[k] % 8 == 0 and (b[k + 4] ~= 0 or b[k + 3] ~= 0) then
            local p = b[k] + b[k + 1] * 0x100 + b[k + 2] * 0x10000 + b[k + 3] * 0x1000000 + b[k + 4] * 0x100000000 + b[k + 5] * 0x10000000000
            if p < base or p >= base + size then
              local kind, c = readQword(p), nil
              if kind and kind > base and kind < base + size then c = readQword(p + 0x20) end
              if c and c > 100 and c < 1000 and gmh.index(p, c) then gmh.slot = first + at + k - 1; return gmh.slot end
            end
          end
        end
      end
    end
  end
end
-- reads the names once: name -> place in the list
function gmh.index(p, count)
  local list, names = readQword(p + 0x18), {}
  if not list or list == 0 then return false end
  for i = 0, count - 1 do
    local at = readQword(list + i * 24)
    local name = at and at > 0x10000 and readString(at, 40)
    if not name or name == "" then return false end
    names[name] = i * 24 + 8
  end
  if not (names.MeatsConsumed and names.AnimalsKilled and names.TimePlayed) then return false end
  gmh.names = names
  return true
end
function gmh.counter(name)
  local slot = gmh.counters()
  local p = slot and readQword(slot)
  local list = p and p ~= 0 and readQword(p + 0x18)
  return list and list ~= 0 and readQword(list + gmh.names[name]) or nil
end
function gmh.hold(name, rec)
  local c = gmh.counter(name)
  local v = c and readInteger(c + 0x20)
  if not v then gmh.lpid = nil; error("The counters of the game were not found. Choose KingdomCome.exe (computer icon, top left), load a save, then try again.") end
  gmh.held[name] = {keep = v, rec = rec}
  if not gmh.holder then
    gmh.holder = createTimer(nil, false); gmh.holder.Interval = 100
    gmh.holder.OnTimer = function() pcall(gmh.keep) end
  end
  gmh.played = nil; gmh.holder.Enabled = true
end
function gmh.letgo(name)
  gmh.held[name] = nil
  if not next(gmh.held) and gmh.holder then gmh.holder.Enabled = false end
end
-- ten times a second. The time played (hours) runs on evenly; a jump means that a save was loaded: then its own values count
function gmh.keep()
  local t = gmh.counter("TimePlayed")
  local played = t and readDouble(t + 0x28)
  if not played then                                             -- the game was closed
    for name, h in pairs(gmh.held) do gmh.letgo(name); gmh.untick(h.rec) end
    gmh.lpid = nil; return
  end
  local step = gmh.played and played - gmh.played
  gmh.played = played
  if not step or step < 0 or step > 0.002 then gmh.wait = 5 elseif (gmh.wait or 0) > 0 then gmh.wait = gmh.wait - 1 end
  for name, h in pairs(gmh.held) do
    local c = gmh.counter(name)
    local v = c and readInteger(c + 0x20)
    if v then
      if gmh.wait > 0 or v < h.keep then h.keep, h.more = v, nil    -- another save, or the counter went down by itself
      elseif v == h.keep then h.more = nil
      elseif h.more then writeInteger(c + 0x20, h.keep); h.more = nil
      else h.more = true end                                     -- first look once more, a save could be loading at this moment
    end
  end
end
