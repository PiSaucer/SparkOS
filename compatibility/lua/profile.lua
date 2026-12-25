-- SPDX-License-Identifier: GPL-2.0-only
-- Local profile adapter for legacy LÖVE applications.
local Profile = {}

local function quote(value)
    local text = tostring(value)
    if text:find("%z") then
        return nil
    end
    return "'" .. text:gsub("'", "'\\''") .. "'"
end

local function command(...)
    local root = os.getenv("SUNQUESTOS_COMPAT_ROOT")
    if not root or root == "" then
        print("[SunQuestOS] SUNQUESTOS_COMPAT_ROOT is not set")
        return nil
    end
    local cli = quote(root .. "/bin/kano-profile-cli")
    if not cli then return nil end
    local arguments = {"'/usr/bin/python3'", cli}
    for _, value in ipairs({...}) do
        local quoted = quote(value)
        if not quoted then
            print("[SunQuestOS] Refusing argument with NUL byte")
            return nil
        end
        table.insert(arguments, quoted)
    end
    return table.concat(arguments, " ")
end

local function read(...)
    local cmd = command(...)
    if not cmd then return nil end
    local stream = io.popen(cmd, "r")
    if not stream then return nil end
    local value = stream:read("*a")
    local ok = stream:close()
    if ok == false then return nil end
    value = value:gsub("[\r\n]+$", "")
    if value == "" or value == "VARIABLE_NOT_FOUND" then return nil end
    return value
end

function Profile.game()
    local game = love.filesystem.getIdentity()
    local value = read("game_profile", game) or ""
    local level, xp, ready = value:match("^(%d+),(%d+),([01])$")
    if not level then return nil end
    local stats = string.format("Level %s  /  %s XP", level, xp)
    print("[SunQuestOS] " .. game .. " " .. stats .. " sprite=" .. ready)
    return stats, ready == "1"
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

function Profile.saveStoryProgress(percentage)
    local cmd = command("save_story_progress", percentage)
    if not cmd then return false end
    local result = os.execute(cmd)
    if result ~= 0 and result ~= true then
        print("[SunQuestOS] Could not update Story Mode discovery")
        return false
    end
    return true
end

function Profile.saveMinigame(key, value)
    local cmd = command("save_app_state_variable", "love-minigames", key, value)
    if not cmd then return false end
    local result = os.execute(cmd)
    if result ~= 0 and result ~= true then
        print("[SunQuestOS] Failed to save minigame profile: " .. tostring(key))
        return false
    end
    print("[SunQuestOS] Saved minigame profile: " .. tostring(key))
    return true
end

return Profile
