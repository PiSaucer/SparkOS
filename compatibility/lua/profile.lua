-- SPDX-License-Identifier: GPL-2.0-only
-- Local profile adapter for legacy LÖVE applications.
local Profile = {}

local function quote(value)
    return "'" .. tostring(value):gsub("'", "'\\''") .. "'"
end

local function command(...)
    local root = assert(os.getenv("SPARKOS_COMPAT_ROOT"))
    local arguments = {"'/usr/bin/python3'", quote(root .. "/bin/kano-profile-cli")}
    for _, value in ipairs({...}) do
        table.insert(arguments, quote(value))
    end
    return table.concat(arguments, " ")
end

local function read(...)
    local stream = io.popen(command(...), "r")
    if not stream then return nil end
    local value = stream:read("*a")
    stream:close()
    value = value:gsub("[\r\n]+$", "")
    if value == "" or value == "VARIABLE_NOT_FOUND" then return nil end
    return value
end

function Profile.username()
    return read("local_username")
end

function Profile.levels(app)
    local value = read("levels", app) or ""
    local level, shared = value:match("^(%d+),(%d+)$")
    return tonumber(level) or 0, tonumber(shared) or 0
end

function Profile.get(app, key)
    return read("load_app_state_variable", app, key)
end

function Profile.saveMinigame(key, value)
    local result = os.execute(command("save_app_state_variable", "love-minigames", key, value))
    if result ~= 0 and result ~= true then
        print("[SparkOS] Failed to save minigame profile: " .. tostring(key))
        return false
    end
    print("[SparkOS] Saved minigame profile: " .. tostring(key))
    return true
end

return Profile
