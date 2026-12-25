# Story Mode Inventory & Legacy Exec Audit (Sprint 4 / M3.1, M3.7)

## Content Inventory (`apps/story-mode/res/`)

- **Maps:** 54 Lua map modules
  - `overworld/`: 51 maps (`beach`, `camcaverns01`, `cove01`–`cove03`, `cove01b`, `cove_lighthouse01`–`04`, `dev`, `etherstation`, `hdmi01`–`02`, `jungle01`–`03`, `logiclake01`–`04`, `logiclake_farmhouse*`, `mines01`–`03`, `plains01`–`04`, `portether01`–`05` + interiors, `_termsition03`, `village01`–`02` + houses + `village_moma0`–`2`).
  - `terminalForest/`: 3 maps (`_termsition01`, `termsition02`, `termsition03`).
- **Quests:** 14 quest modules (`apps/story-mode/res/quests/overworld/`):
  - `asterixQuest1`, `audioQuest`, `hdmiQuest`, `LogicLakeNerdQuest`, `makeArtQuest`, `makeArtQuest2`, `minecraftQuest`, `MrInfoQuest1`, `pongQuest`, `portetherMayorQuest1`, `powerQuest`, `rivalKidQuest1`, `terminalQuest`, `tildeQuest1`.
- **Dialogues:** 50 Lua dialogue files under `apps/story-mode/res/dialogues/`.

## Legacy `os.execute` / `io.popen` Call Sites (7 total)

| File & Line | Call | SunQuestOS Status |
| --- | --- | --- |
| `system/profileManager.lua:291, 301` | `io.popen("jq ...")` in `loadUsername` | Bypassed when `SunQuestProfile` is loaded (uses `compatibility/lua/profile.lua`). |
| `system/profileManager.lua:324` | `io.popen("jq ...")` in `getAppInfo` | Bypassed when `SunQuestProfile` is loaded. |
| `system/profileManager.lua:349` | `io.popen("jq ...")` in `getMakeArtLevel` | Legacy fallback only; migrate in M4.2 when Make Art local backend lands. |
| `system/utils.lua:446` | `os.execute(LAUNCHER.." "..cmd)` | Bypassed when `SUNQUESTOS_LAUNCH_REQUEST` is set by `scripts/run-story-mode.py`. |
| `system/utils.lua:462, 464` | `os.execute`/`io.popen` in `Utils.launchCmd` | Legacy helper; `getOverscan()` already bypasses it when `SunQuestProfile` is loaded. |

## Trigger Mapping (`scripts/run-story-mode.py` & `system/utils.lua`)

| Trigger / App | Status | Notes |
| --- | --- | --- |
| `make-pong` | Active | Supervisor launches `scripts/import-make-pong.py run`. |
| `pong` | Active | Supervisor launches `love .` in `apps/pong`. |
| `flappy-judoka` | Active | Supervisor launches `love .` in `apps/flappy-judoka`. |
| `make-art` / `kano-draw` | Unavailable (honest message) | Pending safe offline save/load backend (M4.2). |
| `make-minecraft` / `hack-minecraft` | Unavailable (honest message) | Requires ARM64 replacement for 32-bit `minecraft-pi`. |
| `make-snake` | Unavailable (honest message) | Pending M4.6 Story Mode trigger integration. |
| `terminal-quest` | Unavailable (honest message) | Pending M4.8 Story Mode trigger integration. |

## Pending Live Raspberry Pi 5 Gameplay Verification

- **M3.3 / P1** — Play through reachable maps/regions (SD Beach, Terminal Forest, map/codex) and verify save migration.
- **M3.4 / P1** — Verify Pong input, physics, rematch, completed-only score saving, avatar sprite, and audio.
- **M3.5 / P1** — Complete all 16 Make Pong lessons, save/reopen/export, runner isolation, and XP sync.
- **M3.6 / P1** — Verify Flappy Judoka gameplay, monotonic high-score saving, and Story Mode return.
- **M3.8 / P1** — Test clean profile start, corrupt save recovery, power-loss resilience, 720p/1080p, and Pi 5 performance offline.
