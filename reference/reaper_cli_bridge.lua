-- REAPER CLI Bridge resident script for REAPER 7.79/Linux.
-- A single deferred ReaScript owns a filesystem inbox and returns JSON responses.

local function script_path()
  local src = debug.getinfo(1, "S").source or ""
  if src:sub(1, 1) == "@" then src = src:sub(2) end
  return src
end

local function dirname(path)
  return (path:gsub("[/\\]+$", ""):match("^(.*)[/\\]") or ".")
end

local script = script_path()
local repo_root = dirname(dirname(script))
local runtime = repo_root .. "/.runtime"
local inbox = runtime .. "/inbox"
local responses = runtime .. "/responses"
local session_file = runtime .. "/session.json"

reaper.RecursiveCreateDirectory(inbox, 0)
reaper.RecursiveCreateDirectory(responses, 0)

local function json_escape(s)
  s = tostring(s or "")
  s = s:gsub("\\", "\\\\")
  s = s:gsub('"', '\\"')
  s = s:gsub("\b", "\\b")
  s = s:gsub("\f", "\\f")
  s = s:gsub("\n", "\\n")
  s = s:gsub("\r", "\\r")
  s = s:gsub("\t", "\\t")
  s = s:gsub("[%z\1-\31]", function(c) return string.format("\\u%04x", c:byte()) end)
  return '"' .. s .. '"'
end

local function json_value(v)
  local t = type(v)
  if t == "nil" then return "null" end
  if t == "boolean" then return v and "true" or "false" end
  if t == "number" then
    if v ~= v or v == math.huge or v == -math.huge then return "null" end
    return string.format("%.15g", v)
  end
  return json_escape(v)
end

local function json_object(tbl)
  local keys = {}
  for k, _ in pairs(tbl) do keys[#keys + 1] = k end
  table.sort(keys)
  local out = {}
  for _, k in ipairs(keys) do
    out[#out + 1] = json_escape(k) .. ":" .. json_value(tbl[k])
  end
  return "{" .. table.concat(out, ",") .. "}"
end

local function atomic_write(path, content)
  local tmp = path .. ".tmp"
  local f, err = io.open(tmp, "wb")
  if not f then return false, err end
  f:write(content)
  f:flush()
  f:close()
  local ok, rename_err = os.rename(tmp, path)
  if not ok then
    os.remove(tmp)
    return false, rename_err
  end
  return true
end

local function percent_decode(s)
  s = tostring(s or "")
  s = s:gsub("+", " ")
  return (s:gsub("%%(%x%x)", function(h) return string.char(tonumber(h, 16)) end))
end

local function read_request(path)
  local f = io.open(path, "rb")
  if not f then return nil, "cannot open request" end
  local request = {}
  for line in f:lines() do
    local key, value = line:match("^([^\t]+)\t(.*)$")
    if key then request[key] = percent_decode(value) end
  end
  f:close()
  if not request.id or request.id == "" then return nil, "request missing id" end
  if not request.command or request.command == "" then return nil, "request missing command" end
  return request
end

local function detect_reaper_pid()
  local f = io.open("/proc/self/stat", "rb")
  if not f then return -1 end
  local line = f:read("*l") or ""
  f:close()
  return tonumber(line:match("^(%d+)")) or -1
end

local reaper_pid = detect_reaper_pid()
local session_id = string.format("r%d-%.6f", reaper_pid, reaper.time_precise())
local running = true
local last_heartbeat = 0

local function active_project_path()
  local _, path = reaper.EnumProjects(-1, "")
  return path or ""
end

local function state_payload()
  return {
    ok = true,
    session_id = session_id,
    reaper_pid = reaper_pid,
    bridge_root = repo_root,
    runtime_root = runtime,
    app_version = reaper.GetAppVersion(),
    project = active_project_path(),
    project_dirty = reaper.IsProjectDirty(0) ~= 0,
    play_state = reaper.GetPlayState(),
    cursor = reaper.GetCursorPosition(),
    track_count = reaper.CountTracks(0),
    bridge_time = reaper.time_precise()
  }
end

local function write_session()
  local payload = state_payload()
  payload.heartbeat = reaper.time_precise()
  atomic_write(session_file, json_object(payload) .. "\n")
end

local function number_arg(req, name)
  local value = tonumber(req[name] or "")
  if not value or value ~= value or value == math.huge or value == -math.huge then
    return nil, "invalid numeric argument: " .. name
  end
  return value
end

local function execute(req)
  local command = req.command
  local result = state_payload()
  result.request_id = req.id
  result.command = command

  -- os.time has whole-second precision. Reject conservatively within the
  -- final second rather than execute a command after the caller's deadline.
  local expires_at = number_arg(req, "expires_at")
  if not expires_at or os.time() >= math.floor(expires_at) then
    result.ok = false
    result.error = "request expired or missing valid expires_at; command not executed"
    return result
  end

  if command == "ping" or command == "status" then
    return result
  elseif command == "transport.play" then
    reaper.OnPlayButton()
  elseif command == "transport.pause" then
    reaper.OnPauseButton()
  elseif command == "transport.stop" then
    reaper.OnStopButton()
  elseif command == "transport.goto_start" then
    reaper.SetEditCurPos(0.0, true, false)
  elseif command == "cursor.get" then
    -- State payload already contains the cursor.
  elseif command == "cursor.set" then
    local seconds, err = number_arg(req, "seconds")
    if not seconds then
      return {ok = false, request_id = req.id, command = command, error = err,
              session_id = session_id, reaper_pid = reaper_pid}
    end
    if seconds < 0 then seconds = 0 end
    reaper.SetEditCurPos(seconds, true, false)
  elseif command == "project.save" then
    reaper.Main_SaveProject(0, false)
  elseif command == "bridge.stop" then
    running = false
  else
    return {ok = false, request_id = req.id, command = command,
            error = "unsupported command", session_id = session_id,
            reaper_pid = reaper_pid}
  end

  local refreshed = state_payload()
  refreshed.request_id = req.id
  refreshed.command = command
  return refreshed
end

local function response_path(id)
  return responses .. "/" .. id .. ".json"
end

local function process_file(name)
  local file_id = name:match("^([0-9a-f]+)%.req$")
  if not file_id or #file_id ~= 32 then return end
  local path = inbox .. "/" .. name
  local req, err = read_request(path)
  if req and req.id ~= file_id then
    req, err = nil, "request id does not match filename"
  end
  local response
  if req then
    local ok, value = pcall(execute, req)
    if ok then
      response = value
    else
      response = {ok = false, request_id = req.id, command = req.command,
                  error = tostring(value), session_id = session_id,
                  reaper_pid = reaper_pid}
    end
  else
    local fallback_id = name:gsub("%.req$", "")
    response = {ok = false, request_id = fallback_id, error = err,
                session_id = session_id, reaper_pid = reaper_pid}
  end
  local id = response.request_id or name:gsub("%.req$", "")
  atomic_write(response_path(id), json_object(response) .. "\n")
  os.remove(path)
end

local function cleanup()
  local f = io.open(session_file, "rb")
  if f then
    local content = f:read("*a") or ""
    f:close()
    if content:find(json_escape(session_id), 1, true) then os.remove(session_file) end
  end
end

reaper.atexit(cleanup)
write_session()

local function loop()
  -- Snapshot filenames before deleting anything. REAPER's directory iterator can
  -- otherwise hand the just-removed entry back to a tight index-0 loop, which
  -- risks overwriting a successful response with a spurious read error.
  local names = {}
  local i = 0
  while #names < 32 do
    local name = reaper.EnumerateFiles(inbox, i)
    if not name then break end
    if name:match("%.req$") then names[#names + 1] = name end
    i = i + 1
  end
  for _, name in ipairs(names) do process_file(name) end

  local now = reaper.time_precise()
  if now - last_heartbeat >= 0.5 then
    write_session()
    last_heartbeat = now
  end

  if running then reaper.defer(loop) end
end

loop()
