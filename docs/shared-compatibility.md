# Shared compatibility services

SunQuestOS now has a native Python 3 profile service and a small Lua adapter.
The original profile path remains the source of truth:

- `~/.kanoprofile/profile/profile.json`: local identity
- `~/.kanoprofile/apps/make-pong/state.json`: completion, shares and statistics
- `~/.kanoprofile/apps/love-minigames/state.json`: last finished Pong match
  (`pong_result`) and Flappy Judoka high score (`flappy_judoka_best_score`)

The service preserves unknown state fields, rejects malformed state rather than
resetting it, and uses file locks and atomic writes for cooperating writers.
An unfinished Pong match is not recorded. Flappy's high score cannot decrease.
Make Pong's existing XP rules remain unchanged; no new account is required.

## Usage

Close the educational apps before updating the checkout. Initialize the profile:

```sh
python3 compatibility/bin/kano-profile-cli init
python3 compatibility/bin/kano-profile-cli local_username
python3 compatibility/bin/kano-profile-cli show make-pong
```

Existing profile values are preserved. A missing local identity is filled from
the current Linux login. No cloud credentials are created or used by the
managed profile readers.

Start Story Mode using the existing supervisor:

```sh
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export WAYLAND_DISPLAY=wayland-0
export SDL_VIDEODRIVER=wayland
export QT_QPA_PLATFORM=wayland
python3 scripts/run-story-mode.py
```

Managed launches set a process-scoped environment. No compatibility files
are installed under /usr/bin, no daemon runs, and root is not required.

## Integration and test checklist

1. Before launching, record Make Pong's current level. Verify it remains the
   same after initializing the local identity.
2. Launch Pong through Mr. Pong. Finish a match (one side scores three).
   Exit and verify Story Mode resumes and logs the score.
3. Launch Make Pong, finish a new challenge, and verify Story Mode reloads
   the updated level and the existing XP calculation still works.
4. Launch Flappy Judoka from its existing Story Mode entry. Play and close
   the game. Verify the best score is saved and never reduced by a later run.
5. Close Story Mode and ensure the supervisor exits normally.

```sh
python3 compatibility/bin/kano-profile-cli show love-minigames
python3 compatibility/bin/kano-profile-cli show make-pong
python3 tests/test_shared_profiles.py
python3 tests/test_make_pong_import.py
python3 tests/test_terminal_quest_profile.py
```

Profile files, lock files, generated projects and recovered runtime assets
remain local. No data is transmitted to a server by these new services.

## Scope and limitations

- The compatibility CLI intentionally implements only the currently needed
  profile operations. Unsupported writes return errors.
- Managed Lua apps skip legacy tracking, use zero overscan on the modern
  desktop, and treat legacy Kano cloud and update services as unavailable.
  Those results are not statements about actual network connectivity or
  real SunQuestOS updates.
- Direct unmanaged LÖVE launches retain their legacy fallbacks.
- Flappy Judoka is now allowlisted in the supervisor, but hardware gameplay
  and quest synchronization must be tested on the Pi.
- Terminal Quest now uses the shared `ProfileStore` for app state
  (`apps/terminal-quest/kano_profile/apps.py`, covered by
  `tests/test_terminal_quest_profile.py`). Other legacy Python 2 profile tools
  are not migrated to this writer; do not run old profile writers concurrently
  with managed apps. The shared store does not provide learner code sandboxing,
  account switching, or a complete replacement for the old profile service.
- Keep the existing ignored Make Pong runtime and archive. This change does
  not distribute recovered assets or make a fresh clone self-contained.
