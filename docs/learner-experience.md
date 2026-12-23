# Offline learner profile

To start the Kano Dashboard (which opens Profile from both the Profile tile and user header), run:

```sh
python3 scripts/run-dashboard.py
```

See [Development Guide](development.md) for preparing `.local/dashboard-runtime/` and configuring Wayland over SSH.

From the SunQuestOS checkout you can also launch Profile screens directly:

```sh
python3 scripts/run-profile.py --profile
python3 scripts/run-profile.py --character-editor
python3 scripts/run-profile.py --account-settings
python3 scripts/run-profile.py --password
```

Use a graphical session with GTK 3. The last option focuses Change password on the Account screen. Restart an already running dashboard to load the new Python backend. Profile opens Character, with Edit, Save changes and Discard. Badges shows earned and locked awards. Account lists saved files in the folders and extensions specified by Kano's app_profiles.json. It does not launch those projects.

XP uses local application states and completed quests. The dashboard ring shows progress between consecutive thresholds and fills at the maximum level. The original challenge counter sums app levels. It does not infer challenge completions from saved files.

Linux supplies the login and full name. Profile mirrors them to ~/.kanoprofile/profile/profile.json on launch. Save name uses PolicyKit and chfn. Change password runs passwd in the system terminal. Administrator reset uses PolicyKit to authorize passwd for the current login. An administrator can also use the system's passwd utility from their own session if the learner is locked out. SunQuestOS never receives the password. The desktop needs a PolicyKit authentication agent and x-terminal-emulator.

## Login migration

Plan rename in Account checks availability only. It does not schedule an operation. The maintenance script is for a separate administrator using an independently trusted checkout outside the learner's home. Never run the script itself with sudo. Only individual native commands request sudo.

1. Keep an independent administrator console open. Verify a second login works. Back up the home, /etc/passwd, /etc/shadow, /etc/group, /etc/gshadow and both autologin files securely. Record the learner's UID, GID and groups. Review user-specific sudoers, SSH AllowUsers, scheduled jobs, services and external paths. These policies need manual review and are not rewritten.
2. Sign the learner out of the graphical desktop, SSH and console. Prevent automatic re-login during maintenance. Stop any remaining user services. The tool refuses active processes and nonstandard homes.
3. Substitute real login names for OLD and NEW. Preview first, review the listed changes, then explicitly apply and confirm the old login.

```sh
python3 scripts/rename-learner.py OLD NEW
python3 scripts/rename-learner.py OLD NEW --apply
```

4. The script uses usermod to rename the login and move /home/OLD to /home/NEW. It keeps numeric ownership and the existing group names. A compatibility symlink at /home/OLD keeps absolute desktop paths usable. Reserve OLD while that link exists. It updates matching Raspberry Pi LightDM and tty1 autologin lines in /etc/lightdm/lightdm.conf and /etc/systemd/system/getty@tty1.service.d/autologin.conf. Each changed file gets a .sunquestos-backup copy.
5. Verify id NEW, home ownership, SSH keys, a new SSH connection using NEW, permissions, SunQuestOS startup and learner data before closing the administrator console. Check autologin after a controlled reboot. Profile reconciles the learner identity on first launch.

### Recovery

The system commands are separate and can partially succeed. On any error stay signed in as the independent administrator. Do not reboot or retry blindly. Inspect both logins with getent passwd and examine both home paths with ls -ld. Restore changed autologin files from their backups. If the new login and home both exist, stop all its sessions, remove only the compatibility symlink after verifying its target with readlink, then reverse the migration with sudo usermod -l OLD -d /home/OLD -m NEW. If the home did not move or both directories contain data, preserve both and reconcile them against the backup before changing any paths. Verify the original UID, groups and login access again.

## Verification

Run python3 -B -m unittest discover -s tests. For graphical checks use a disposable learner. Test a fresh profile, badge navigation, changing then discarding an avatar, saving and reopening it, and dashboard refresh. Test cancelled and successful PolicyKit prompts, password change and administrator reset with a disposable login. Complete a full rename and recovery rehearsal on a spare installation before migrating the primary desktop.

### Raspberry Pi 5 verification record

A disposable local Linux learner passed chfn full-name changes, an ordinary passwd change with the current password, an administrator passwd reset, and PAM logins after each operation. The maintenance script migrated the login and home, then reversed the migration after the test removed the verified compatibility link. UID, GID, supplementary groups, file ownership, a marker in .ssh and learner metadata survived both moves. The disposable account and home were removed. This exercised native commands under sudo. Graphical PolicyKit prompts, remote SSH connections and reboot autologin were outside this run.

The dashboard's QML Profile action launched the full GTK window and refreshed the displayed XP from 89 to 389 after a change to a test copy. Both the profile tile and user header use the full Profile launcher.

The recovered 2018 Profile window used Character and Badges. The 734 × 596 layout and all 803 recovered image files are retained. The port uses updated GTK selectors and the bundled Bariol fonts. Account is a SunQuestOS extension. Window borders and theme details depend on the compositor.

## Story Mode and Pong

Open Story Mode or Pong from the dashboard. For a standalone Story Mode session run `python3 scripts/run-story-mode.py`. Use M to open the map. The map shows the learner's Kano level, XP and most recent completed Pong result. Pong shows the learner's portrait and progression below the playfield.

On launch, the shared profile CLI reads the saved avatar locally, composes the original directional sprite layers in Kano's drawing order, and atomically publishes a 128 × 160 sheet in the game's LÖVE data directory. Previewing an outfit leaves the saved character alone. Save your edits and reopen either game to use the new look. Terminal Forest retains its original special character.

Kano's recovered xp.json awards XP for Make Pong challenges. Standalone Pong saves a completed score with learner goals first, including when the learner immediately starts a rematch. Neither a match nor discovering map locations adds synthetic XP. Story Mode keeps the original map, quests and position in its LÖVE save. On save it also publishes the original overworld discovery percentage to ~/.kanoprofile/apps/kano-overworld/state.json. The dashboard reads that percentage and refreshes the location preview when the game closes.

The Pi test used an isolated display, a private network namespace with only loopback, copied learner data, and instrumented game copies with audio disabled. The test triggered the real launch request, simulated the deciding goal at 2–1, restarted the match, and returned to SD Beach at the same coordinates. In a separate progression check, advancing the copied Make Pong state from challenge 8 to 9 through the shared store raised 89 XP to 124. Story Mode and the dashboard agreed on 40% discovery. No live game progress was advanced.

## Welcome and first-run mode

Run `python3 scripts/run-welcome.py` from a desktop session to preview the restored offline Kano welcome flow (`intro` → `bugs` → `drag-and-drop` → `audio-lab` → `wifi` → `desktop`). Click Next to advance, press `Ctrl+Shift+N` to skip a stage, or press Escape to exit. Preview mode is read-only and does not save avatar edits or write `~/.init-flow.json`.

For per-user first-run mode (including additional Linux accounts on the same Pi), run:

```sh
python3 scripts/run-welcome.py --first-run
```

Each Linux user has their own `~/.init-flow.json` completion flag. If it already marks `"completed": true`, `--first-run` exits immediately (`--force` overrides this). In first-run mode, Character Creator edits save to that user's own profile and completion writes `~/.init-flow.json` atomically. A tracked XDG autostart template is provided at `desktop/first-run/xdg/sunquestos-welcome.desktop`.

The `wifi` stage replaces the legacy X11 `Gtk.Socket` plug with a Wayland-safe `nmcli` panel and a **Continue Offline** option. The `desktop` stage removes the discontinued Kano World step and online profile sync icon. The legacy `OverscanOld` and `Wallpaper` stages remain skipped.
