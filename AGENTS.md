# AGENTS.md — SunQuestOS

## Project Overview

SunQuestOS is an open-source project dedicated to restoring, modernizing, and extending the original Kano OS experience for modern Raspberry Pi hardware.

The goal is to preserve the original Kano educational experience while replacing obsolete dependencies, discontinued cloud services, unsupported operating system components, and legacy hardware requirements.

SunQuestOS is not intended to be an independently redesigned educational desktop. Preserve the original Kano interface, artwork, educational applications, games, progression systems, and interaction patterns whenever practical.

## Project Principles

- Preserve the original Kano experience.
- Support modern Raspberry Pi hardware, starting with Raspberry Pi 5.
- Operate entirely offline for core educational functionality.
- Never require a Kano World account.
- Preserve local learner data, creations, achievements, and progression.
- Prefer native applications over emulation.
- Modernize existing implementations before replacing them.
- Preserve upstream source history, copyright notices, and attribution.
- Make builds, installations, and development workflows reproducible.
- Avoid unnecessary architectural complexity.
- Verify functionality before declaring a component complete.

## Development Environment

Primary development hardware:

- Raspberry Pi 5 Model B, 4 GB RAM
- ARM64 architecture
- Raspberry Pi OS based on Debian 13 Trixie
- Labwc Wayland desktop
- Python 3.13
- GTK 3
- Qt 5 / PyQt5
- Qt 6 / PyQt6
- LÖVE 11.x
- PipeWire
- NetworkManager

Development is frequently performed remotely through SSH from another computer, with graphical applications tested through the Raspberry Pi's existing Wayland session and VNC.

Do not assume an SSH session has access to a graphical display without configuring the appropriate environment.

Typical graphical environment:

```bash
export XDG_RUNTIME_DIR="/run/user/$(id -u)"
export WAYLAND_DISPLAY=wayland-0
export GDK_BACKEND=wayland
export QT_QPA_PLATFORM=wayland
```

These values describe the current development environment. Detect actual session values when implementing production launchers.

## Repository and Workspace

The primary development workspace is:

```text
~/Projects/SunQuestOS
```

The upstream recovery workspace is:

```text
~/Projects/kano-recovery
```

The recovered Kano filesystem is located at:

```text
~/Projects/kano-recovery/rootfs
```

### Mandatory Workspace Rules

- Perform as much development as possible inside the SunQuestOS Git repository.
- Do not use `kano-recovery` as the primary development workspace.
- Copy necessary recovered files into appropriate SunQuestOS directories when needed.
- Treat the recovery filesystem as a reference and resource source.
- Keep generated runtimes, temporary files, recovered archives, and local testing data under `.local/`.
- Do not commit `.local/` contents.
- Do not hardcode `/home/asaucer` or other developer-specific paths.
- Resolve repository paths dynamically.
- Do not depend on the repository being installed in a specific user's home directory.
- Do not modify the recovered filesystem unnecessarily.
- Do not overwrite unrelated user changes.

## Repository Structure

```text
SunQuestOS/
├── apps/
│   ├── flappy-judoka/
│   ├── make-art/
│   ├── make-pong/
│   ├── make-snake/
│   ├── pong/
│   ├── story-mode/
│   └── terminal-quest/
├── compatibility/
│   ├── bin/
│   └── learner/
├── core/
│   ├── profiles/
│   ├── settings/
│   ├── toolset/
│   └── updater/
├── desktop/
│   ├── dashboard/
│   ├── first-run/
│   ├── manager/
│   └── shell/
├── docs/
├── image/
├── modules/
├── packaging/
├── scripts/
├── src/
│   └── sunquestos_core/
├── tests/
├── .local/
├── AGENTS.md
├── README.md
├── ROADMAP.md
└── LICENSE
```

Inspect the actual repository before assuming that every listed directory or proposed component exists.

## Upstream Source Preservation

SunQuestOS incorporates original Kano source code and community-maintained ports.

When modifying upstream components:

- Preserve original copyright and license headers.
- Preserve upstream Git history where practical.
- Prefer small, understandable compatibility patches.
- Avoid unnecessary formatting changes.
- Document substantial behavioral changes.
- Verify that external repositories exist before recommending or importing them.
- Pin imported upstream revisions.
- Record the origin of recovered files.
- Review redistribution rights before committing recovered assets.

Do not assume that all files recovered from a Kano OS image are freely redistributable simply because the surrounding application is open source.

Do not remove original functionality merely because it has not been restored yet.

Temporarily disable unsupported functionality when necessary and document why it is unavailable.

## Original User Interface

Preserving the original Kano interface is a project requirement.

This includes:

- Original Kano Dashboard
- Original Kano Profile application
- Original Character Creator
- Story Mode
- Original educational applications
- Original icons and artwork
- Original navigation and interaction patterns
- Original XP and achievement systems
- Original onboarding experience

Do not replace an original application with a newly designed interface unless explicitly requested or restoration is demonstrably impractical.

Replace obsolete backends while retaining original frontend interfaces wherever possible.

## Offline-First Architecture

Core SunQuestOS functionality must not require internet access.

The following must work locally:

- Learner account creation
- Username and display name management
- Password management
- Character customization
- Profile pictures
- XP and levels
- Achievements and badges
- Challenge completion
- Educational applications
- Story Mode
- Game progression
- Local project creation and saving
- Previously installed educational content

Optional internet-dependent applications may remain available, but their failure must not prevent core SunQuestOS functionality.

Do not restore discontinued Kano World authentication, registration, synchronization, or mandatory cloud dependencies.

When legacy code attempts to contact Kano World, replace the relevant behavior with an appropriate local implementation.

Do not falsely report successful synchronization or internet connectivity.

## Shared SunQuestOS Core

Shared modern functionality belongs under:

```text
src/sunquestos_core/
```

Avoid implementing separate, competing profile systems for individual applications.

Existing shared profile functionality is implemented in:

```text
src/sunquestos_core/profiles.py
```

Use the existing `ProfileStore` where appropriate.

Shared services should eventually cover:

- Learner identity
- Avatar configuration
- Local profile persistence
- Application progression
- XP and levels
- Achievements
- Account management
- Application launch environments
- Local content management
- Settings
- Updates

Proposed services such as `accounts.py` and `progression.py` should only be introduced when their responsibilities are clearly defined.

## Learner Profile Storage

Preserve compatibility with the original Kano profile format.

Primary profile:

```text
~/.kanoprofile/profile/profile.json
```

Application state:

```text
~/.kanoprofile/apps/<application>/state.json
```

Generated character assets:

```text
~/.character-content/
```

Known character files:

```text
character.png
character_circ_plain.png
character_circ_ring.png
character_inc_env.png
character_inc_env_page2.png
character_log.json
```

Known game sprite locations:

```text
~/.local/share/love/kanoOverworld/res/images/avatar.png
~/.local/share/love/kanoPong/res/images/avatar.png
```

Preserve existing profile fields and unknown metadata.

Do not reset learner progress during migration, initialization, account renaming, or avatar customization.

Use atomic JSON writes and appropriate file locking.

Reject malformed data rather than silently destroying it.

Avoid concurrent legacy and modern profile writers unless their locking and persistence behavior is compatible.

## Profile Isolation and Testing

All profile-related code must respect the intended profile root and home directory.

A previous development issue caused legacy Kano profile paths to resolve to the real Linux home directory even when `HOME` pointed to a temporary preview directory.

Do not repeat this mistake.

For isolated testing, use a temporary home or explicit profile root.

Example:

```bash
cd ~/Projects/SunQuestOS

mkdir -p .local/profile-preview/home

(
    export HOME="$PWD/.local/profile-preview/home"
    export XDG_DATA_HOME="$HOME/.local/share"
    export XDG_CONFIG_HOME="$HOME/.config"
    export XDG_CACHE_HOME="$HOME/.cache"

    /usr/bin/python3 scripts/run-profile.py --character-editor
)
```

Verify that every relevant profile path resolves inside the intended test directory before performing write operations.

Changing `HOME` alone is not a complete security sandbox.

Check for code that uses:

- `pwd.getpwnam()`
- `pwd.getpwuid()`
- `get_home_by_username()`
- Hardcoded home directories
- Global temporary directories
- System-wide configuration paths

Do not modify real learner data during automated tests.

## Character Creator

The original Kano Character Creator has been successfully launched on modern GTK3 and Python 3.

Current working functionality includes:

- Original customization interface
- Character rendering
- Hair, skin, clothing, facial expression, and accessory selection
- Environment selection
- Local avatar generation
- Character configuration persistence
- Restoration of saved character selections
- Dashboard avatar display
- Launching from the dashboard
- Live dashboard avatar refresh

Relevant source:

```text
core/profiles/kano_avatar/
core/profiles/kano_avatar_gui/
core/profiles/kano_profile/
scripts/run-profile.py
```

Continue preserving the original rendering engine and assets.

### Outstanding Character Creator Requirements

- Safe cancellation and discard behavior.
- Prevent permanent game sprites from changing during preview.
- Generate final assets only when saving.
- Validate generated images.
- Handle failed image generation without corrupting the saved profile.
- Keep character configuration and generated assets consistent.
- Restore missing assets when necessary.
- Verify customized sprites inside Story Mode and Pong.
- Verify operation without network access.

Do not assume that a successful application exit means the character was saved.

## Dashboard

The original Kano Dashboard has been ported to PyQt5 and Qt Quick.

Its tracked port is located at:

```text
desktop/dashboard/port/captured/
```

Its generated runtime is located at:

```text
.local/dashboard-runtime/
```

Launch using:

```bash
/usr/bin/python3 scripts/import-dashboard.py run
```

### Dashboard Development Rules

- Modify tracked glue files and source patches.
- Do not make permanent changes exclusively inside the generated runtime.
- Preserve original QML layouts and widgets.
- Maintain importer manifests and checksums when required.
- Ensure changes survive runtime reconstruction.
- Preserve the allowlisted application command resolver.
- Do not execute arbitrary shell commands supplied by legacy application metadata.
- Preserve managed educational application lifecycles.
- Allow independent desktop applications to remain detached when appropriate.

Relevant backend files:

```text
desktop/dashboard/port/captured/glue/backend/context.py
desktop/dashboard/port/captured/glue/backend/commands.py
desktop/dashboard/port/captured/glue/backend/process.py
```

The dashboard currently supports local avatar display and refresh after the Character Creator closes.

The original `app_state.refresh` signal is used to refresh learner information.

Avatar image URLs include a modification timestamp to invalidate Qt image caching.

Preserve this behavior when restoring the full Profile application.

## Current Priority: Full Offline Learner Experience

The current development priority is restoring the complete original Kano Profile application.

The standalone Character Creator is currently used as a temporary replacement when clicking the Kano Profile tile.

Restore the original full Profile application and integrate the existing Character Creator into it.

### Required Functionality

- Actual Linux account username
- Editable Linux account username
- Editable display name
- Password change
- Authorized password reset
- Character customization
- Profile picture
- XP
- Levels
- Progress toward the next level
- Achievements
- Badges
- Challenge statistics
- Locally saved creations
- Offline operation

Relevant original source:

```text
core/profiles/bin/kano-profile-gui
core/profiles/kano_profile_gui/
core/profiles/kano_profile/
core/profiles/kano_avatar_gui/
core/profiles/kano_registration_gui/
core/settings/
```

Inspect existing implementations before creating replacements.

### Proposed Entry Points

Preserve the existing Character Creator launcher:

```bash
python3 scripts/run-profile.py --character-editor
```

Implement additional entry points as appropriate:

```bash
python3 scripts/run-profile.py --profile
python3 scripts/run-profile.py --account-settings
python3 scripts/run-profile.py --password
```

These additional entry points are development targets, not confirmed existing features.

Once the full Profile application works, update the dashboard's Kano Profile command mapping to launch it.

## Linux Account Management

The learner username must represent the actual Linux account username, not merely a cosmetic application alias.

Use the operating system as the authoritative source for account identity.

Read account information through standard Linux interfaces, such as Python's `pwd` module.

### Username Changes

Support actual Linux account renaming.

Preserve:

- UID
- GID and appropriate group memberships
- File ownership
- Home directory contents
- Learner data
- SSH configuration
- Desktop settings
- Application configuration
- Automatic login configuration
- SunQuestOS installation access

Validate usernames and detect collisions.

Do not rename an actively running Linux account directly from its graphical session.

Use an authorized maintenance operation after affected sessions have stopped.

Test account renaming against a disposable test account before enabling it for the primary development account.

Provide a recovery procedure before attempting account migration.

Never rename the current developer account merely to test functionality.

### Display Name

Use the Linux account's GECOS full-name field as the authoritative system display name.

Keep learner metadata consistent with the operating system.

Changing the display name must not rename the Linux login account or move its home directory.

### Password Management

Use native Linux password management and PAM-compatible authentication.

Distinguish between:

- Changing a password with appropriate authentication.
- Resetting a forgotten password through authorized administrator recovery.

Never store passwords in:

- Profile JSON
- Application settings
- Logs
- Command-line arguments
- Git history
- Temporary plaintext files

Do not bypass PAM or system authorization.

Do not introduce blanket passwordless sudo rules.

Do not recreate discontinued Kano World password recovery.

### Privileged Operations

Keep the Profile GUI unprivileged.

Use narrowly scoped, reviewed privileged operations when necessary.

Prefer existing system facilities and PolicyKit authorization.

Privileged helpers must be installed in trusted, administrator-owned locations before production use.

Never authorize root execution of a helper that an ordinary user can modify inside their Git checkout.

Validate all inputs and avoid shell interpolation.

Do not execute destructive account operations automatically.

## XP, Levels, and Achievements

Preserve the original Kano progression system.

Existing rules are located under:

```text
core/profiles/rules/
```

Important files include:

```text
xp.json
levels.json
app_profiles.json
badges/
environments/
```

Existing progression logic is located in:

```text
core/profiles/kano_profile/badges.py
core/profiles/kano_profile/quests.py
core/profiles/kano_profile/apps.py
```

Do not invent a replacement XP system without explicit approval.

Restore and validate the original rules against locally stored application state.

Requirements:

- XP persists across sessions.
- XP calculations are deterministic.
- Levels derive from the original progression rules.
- Level boundaries are tested.
- Existing learner progress is preserved.
- Repeated completion does not incorrectly duplicate XP.
- High scores do not decrease.
- Incomplete games do not count as completed challenges.
- Offline achievements work without Kano World.
- Online-only achievements are handled explicitly.
- Dashboard and Profile application display consistent progression.

The dashboard currently contains placeholder XP and level calculations. Replace them with verified shared progression functionality.

Do not confuse an individual application's level with the learner's overall Kano level.

## Story Mode

Preserve the original Kano Story Mode experience.

Relevant source:

```text
apps/story-mode/
scripts/run-story-mode.py
```

The existing supervisor manages transitions between Story Mode and supported educational applications.

Current supported integrations include:

- Make Pong
- Pong
- Flappy Judoka

Preserve existing Story Mode saves, quest progression, character position, and completed activities.

Do not replace the original world with a newly designed game.

Integrate learner identity, character sprites, XP, and application progression through shared local services.

Verify game transitions, persistence, and restoration on real hardware.

## Python Modernization

Legacy Kano applications were frequently written for Python 2.

Modernize them for Python 3 while preserving behavior.

Common migration requirements include:

- Python 2 print statements
- `iteritems()`, `iterkeys()`, and `itervalues()`
- Dictionary views versus mutable lists
- `xrange`
- `basestring`
- `unicode`
- `__builtin__`
- `imp`
- Removed `file` type
- Removed `time.clock()`
- `itertools.ifilter`
- Bytes versus strings
- Subprocess output decoding
- Modern Pillow resampling constants
- Modern GTK and VTE APIs

Do not blindly apply automated conversions across the entire repository.

Inspect behavior and test affected code.

A successful import or syntax check does not prove runtime compatibility.

## Dependency Management

Prefer supported Raspberry Pi OS and Debian packages.

Use virtual environments when dependencies require isolation.

Do not install packages globally through pip unless explicitly justified.

Do not use `sudo pip`.

Do not disable Debian's externally managed Python protections unnecessarily.

Document required dependencies.

Avoid installing obsolete cloud-related dependencies simply to make discontinued functionality execute.

Do not run `apt autoremove` without reviewing its proposed removals.

## Compatibility Layers

Compatibility code belongs in:

```text
compatibility/
```

The learner compatibility layer currently provides local replacements for legacy internationalization and content-management dependencies.

Compatibility implementations must:

- Preserve required interfaces.
- Clearly document unsupported behavior.
- Avoid hidden network access.
- Avoid falsely reporting successful operations.
- Remain narrowly scoped.
- Include regression tests.

Do not restore an entire obsolete subsystem when only a small local interface is required.

## Testing

Use deterministic tests for exact behavior.

Run relevant tests before declaring a change complete.

Existing test commands include:

```bash
python3 tests/test_shared_profiles.py
python3 tests/test_make_pong_import.py
python3 tests/test_dashboard_import.py
python3 tests/test_learner_i18n.py
python3 tests/test_learner_content.py
python3 tests/test_learner_file_locking.py
python3 tests/test_learner_avatar.py
```

Inspect the repository to confirm which tests currently exist.

Additional diagnostic scripts include:

```bash
python3 scripts/check-learner-imports.py
python3 scripts/check-avatar-config.py
```

Always check:

```bash
git diff --check
git status --short
```

### Test Requirements

- Use temporary directories for test data.
- Do not depend on the developer's real profile.
- Test malformed and missing data.
- Test persistence after restarting applications.
- Test preservation of unknown fields.
- Test failure handling.
- Test concurrent writes where applicable.
- Test offline behavior.
- Test account operations against disposable accounts.
- Verify that runtime reconstruction preserves tracked changes.

### Hardware Verification

Automated tests do not replace graphical testing on Raspberry Pi hardware.

Verify relevant functionality through the actual desktop session.

Do not claim a graphical application works unless it has been launched and tested.

Distinguish between:

- Syntax validation
- Successful imports
- Automated tests
- Application startup
- Interactive functionality
- Persistence verification
- Offline verification
- Real hardware acceptance testing

Do not disconnect the Raspberry Pi's active network interface during remote testing without explicit approval.

## Git Workflow

The primary branch is `main`.

The current Learner Experience development branch is expected to be:

```text
feature/offline-learner-experience
```

Verify the actual branch before making changes.

Before editing:

```bash
git status --short
git branch --show-current
```

Requirements:

- Preserve unrelated modifications.
- Keep commits focused and understandable.
- Do not silently stash or discard user changes.
- Do not force-push.
- Do not rewrite shared history.
- Do not commit generated runtimes.
- Do not commit secrets or private learner data.
- Do not merge or push without authorization.
- Review diffs before committing.
- Update documentation when behavior changes.

Prefer descriptive commit messages.

Examples:

```text
Restore offline Kano Profile application
Integrate native Linux learner account management
Restore original Kano XP calculation
Fix dashboard avatar refresh after profile changes
Add isolated learner profile regression tests
```

## Security and Privacy

SunQuestOS is intended for educational use, including younger learners.

Security requirements include:

- No mandatory cloud accounts.
- No unnecessary telemetry.
- No unauthorized data collection.
- No plaintext password storage.
- No arbitrary privileged command execution.
- No unnecessary root processes.
- No silent modification of Linux accounts.
- No destructive profile migrations.
- No unauthorized network access.
- No secrets committed to Git.

Generated learner code currently runs with ordinary user privileges unless an explicit sandbox is implemented.

Do not describe ordinary subprocess isolation as a security sandbox.

Review archive extraction and imported content handling for path traversal and unsafe filesystem operations.

## Reproducibility

A working development environment is not equivalent to a reproducible installation.

Every restored component should eventually support:

- Documented dependencies.
- Tracked source and compatibility patches.
- Verified upstream or recovered resource origins.
- Repeatable runtime preparation.
- Clean installation.
- Operation without developer-specific paths.
- Automated tests.
- Hardware acceptance testing.

Do not depend on manually copied files without documenting or automating the process.

Do not distribute recovered resources until their redistribution rights have been reviewed.

## Long-Term Roadmap

The general development direction is:

1. Stabilize the original dashboard and restored applications.
2. Complete the offline Learner Experience.
3. Integrate original XP, achievements, and progression.
4. Complete Story Mode integration.
5. Restore additional original educational applications.
6. Restore original first-run setup.
7. Integrate desktop and system settings.
8. Implement reproducible Debian packaging.
9. Build a bootable Raspberry Pi image.
10. Restore optional hardware modules.
11. Implement reliable offline and online updates.
12. Prepare public preview releases.

Do not prioritize additional applications over fixing foundational shared services when those services are required by multiple components.

## Agent Workflow

For every development task:

1. Inspect the current repository and Git status.
2. Understand the original implementation.
3. Identify existing shared services and compatibility layers.
4. Determine the smallest appropriate change.
5. Implement changes inside SunQuestOS.
6. Copy recovered files only when necessary.
7. Add or update relevant regression tests.
8. Run available tests.
9. Review the resulting diff.
10. Perform or document required hardware verification.
11. Update documentation.
12. Report completed work, limitations, and remaining blockers.

Do not repeatedly request information that is already accessible in the repository.

When filesystem or terminal access is available, inspect files directly.

Do not invent file contents, APIs, upstream repositories, test results, or hardware behavior.

## Definition of Done

A component is complete only when:

- Its intended functionality works.
- The original Kano experience is preserved where applicable.
- Core functionality operates offline.
- Learner data is preserved.
- Permanent changes exist in the Git repository.
- Dependencies and runtime preparation are documented.
- Relevant tests pass.
- Required hardware verification is complete.
- Known limitations are documented.
- No unnecessary security regressions are introduced.

## Current Acceptance Target

The immediate Learner Experience milestone is complete when a learner can:

1. Launch SunQuestOS Dashboard.
2. Open the full original Kano Profile application.
3. View their actual Linux username and display name.
4. Change their display name locally.
5. Safely request an actual Linux username change.
6. Change their Linux password.
7. Access authorized password recovery.
8. Customize their original Kano character.
9. Save or discard character changes safely.
10. View their actual XP, level, achievements, and challenge progress.
11. Return to the dashboard and see updated learner information immediately.
12. Launch Story Mode using their customized character.
13. Restart the Raspberry Pi without losing learner data.
14. Perform all core operations without a Kano World account or internet access.

## Final Instructions

SunQuestOS exists to bring the original Kano experience back to life on modern hardware.

Preserve what made Kano special. Modernize what is necessary. Keep the experience local, reproducible, secure, and accessible.

When uncertain, inspect the original implementation before replacing it.

Keep the work in SunQuestOS.
