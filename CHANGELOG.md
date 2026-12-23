# Changelog

All notable changes to **ReaFull** are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project follows [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

---

## [2026.3.6] - 2026-12-23

### Added
- **Lightweight `hub` component**: separated `Scripts/ReaFull/` and `Scripts/__startup.lua` into a dedicated `hub` component included in `reatooled`, `pro-tools`, `core`, and `full` presets, with installed component tracking via `.reafull_manifest`.
- **Template & FXChain hydrator**: added `scripts/hydrate_templates_and_chains.py` for template and FX chain maintenance.
- **Versioned asset cache invalidation**: `install.sh` and `install.py` now track `~/.cache/reafull/.assets_version` and automatically refresh stale cached assets on version upgrades.
- **`aarch64` Python ReaScript detection**: added `/usr/lib/aarch64-linux-gnu` to `merge_reaper_ini()` Python library discovery.

### Changed
- **Theme lineup rebrand**: unified official themes to `ReaPT` (default), `ReaPTC`, `ReaFull`, and `ReaFull Pro` across installer, templates, Hub, and docs.
- **Unified presets & English CLI**: hoisted `REAPRESETS` as single source of truth shared between CLI and `interactive_menu()`, and standardized installer/verifier CLI messages to English.
- **CI quality gates**: expanded `.github/workflows/ci.yml` with `luac -p`, `shellcheck`, full `scripts/*.py` compilation, `VERSION` parity gate, strict read-only `--dry-run` check, and single-component deployment test.
- Asset tarball bumped to `reafull-assets-v2026.3.6.tar.gz` (SHA-256: `ee29ff9bb4eddfaca8f1bef80e50924866f92a0c42f00892b8138408bdef9a31`).

### Fixed
- **Linux case-sensitivity in `community_fx`**: fixed folder mappings in `install.py` and `audit_licenses.py` (`Tilr`, `loser`, `sstillwell`, `schwa`, `ReaFull Digital FX/Sonic Anomaly`) and added `[MISSING]` warnings in `deploy_components()`.
- **Strict read-only `--dry-run`**: `Logger` no longer creates the target directory or log file during dry runs.
- **Uninstaller (`uninstall.sh`)**: now clears `ReaPT` theme references in `reaper.ini`, removes `.reafull_manifest`, and uses `cp -R`.
- **Verification & Audit (`verify_installation.py`, `audit_licenses.py`)**: checks all 4 official themes, validates `analog_fx`/`digital_fx`/`community_fx`/`hub` independently, and fails license audit when cataloged modules are missing.
- **Non-blocking Updater (`ReaFull_Updater.lua`)**: switched updates to asynchronous `reaper.defer` execution using `.reafull_manifest` components and removed unverified remote script execution.

---

## [2026.3.5] - 2026-11-18

### Fixed
- **ReaFull Hub (`ReaFull_Hub.lua`)**: fixed background installer (`run_background_install`) deleting its own result marker immediately, missing `--allow-running-reaper`, and passing `--preset reatooled` which overrode custom `--components` selections; updated font labels (`Electrolize, Orbitron, Roboto, Open Sans`).
- **ReaFull Auto-Updater (`ReaFull_Updater.lua`)**: added `--allow-running-reaper`, exit-code verification before reporting success, and prevented forced reinstallation when already running the latest version.
- **Installer (`install.py`)**:
  - Fixed duplicated `Effects/Effects/` path in `purge_legacy_suite_folders()` for `--profile fresh`.
  - Unified default theme enforcement to `ReaFull PT Dark.ReaperThemeZip` (matching `reaper.template.ini` and `README.md`).
  - Fixed `pro_tools_mode` target directory to `KeyMaps/ProTools` and parsed `reaper-protools.template.ini` dynamically so all 29 Pro Tools overrides stay in sync.
- **Health Check (`scripts/verify_installation.py`)**: enabled extension verification on full checks and made `pro_tools_mode` informational unless explicitly requested.
- **Uninstaller (`uninstall.sh`)**: selective uninstall now also removes `StripTease`, `.reafull` backup INIs, and stale ReaFull theme/splash entries in `reaper.ini`.
- **Documentation & Landing Page**: added `docs/index.html`, removed stale `audio_tuning` / `audio-engine-tuning.md` references across README and wiki, and fixed the Flatpak config path in the FAQ.

---

## [2026.3.4] - 2026-09-04

### Added
- **Fresh-profile legacy cleanup** (`install.py`): on `--profile fresh`, the `analog_fx` and `digital_fx` components now remove stale flat plugin folders inside the suite directories before deploying, eliminating duplicate JSFX entries in the REAPER FX browser after reinstalling over an older layout.
- **Release asset bundle layout fixed**: the versioned tarball now packages contents under an `assets/` root prefix (`assets/Effects/...`) so extraction into `~/.cache/reafull/` yields the exact `~/.cache/reafull/assets/Effects` path that `ensure_assets_available()` resolves. The previous `./`-rooted bundles silently deployed zero components through the remote one-liner flow and broke the CI real-deployment steps.

### Changed
- **JSFX suites reorganized into functional categories**: `assets/Effects/ReaFull Analog FX/` and `assets/Effects/ReaFull Digital FX/` now group plugins by purpose so the REAPER FX-browser hierarchy makes each plugin's role evident at a glance. Analog suite: `Compressors/`, `Mixing & Summing/`, `Drive & Saturation/`, `EQ/`, `Delay/`, `Guitar & Bass/`, `Meters & Analysis/`, `Modulation/`. Digital suite: `EQ/`, `Compressors/`, `Dynamics/`, `Reverb/`, `Delay/`, `Modulation/`, `Meters & Analysis/`, `Generators/`, `Utility/` (Sonic Anomaly sub-suite left intact). Folder references in `reaper-fxoptions.ini`, `reaper-fxfolders.ini`, `reaper-defpresets.ini`, and `reaper-recentfx.ini` were remapped to the new tree; README, `docs/wiki/dsp-suites.md`, and the suite ABOUT files were updated accordingly. FX toolbar hashes are regenerated by REAPER on next scan.
- Asset tarball version bumped to `reafull-assets-v2026.3.4.tar.gz` (SHA-256: `748bceb1458e9d6d4b8dbef1f037add18b88032044bbf34da6de9d198539796d`).

### Removed
- **`audio_tuning` component removed** from the installer, ReaFull Hub, presets, and documentation. ReaFull no longer modifies audio engine settings (`workthreads`, `linux_mlockall`, `alsa_rtprio`, `jack_rtprio`, `linux_disable_pm`, resample modes, device heuristics). Audio configuration is left stock or the user's existing `reaper.ini` values are preserved untouched. The `images/docs/wiki/audio-engine-tuning.md` page was removed. Also removed the hardcoded `workthreads=16` line from `config_templates/reaper.template.ini`.

---

## [2026.3.3] - 2026-09-01

### Changed
- **ReaFull Hub — brand & UI color refresh**: the entire Hub palette now derives from the new splash screen identity (deep navy `#0D1628` background with bright cyan `#00B5DB` accents), applied across header, tabs, cards, buttons, badges, and diagnostic panels for a cohesive branded look.
- **New splash screen asset**: `Splash ReaFull.png` updated with the new ReaFull shield branding and color identity.
- Bubble version and asset tarball bumped to `reafull-assets-v2026.3.3.tar.gz` (SHA-256: `6ad3ae8c6e288ef7749b324e2bfdb6c21aa58cb99290d537397b03083d272030`).

---

## [2026.3.2] - 2026-09-01

### Added
- **ReaFull Hub — 1-Click Automatic Updater**: the updater now downloads and applies the latest release in background via `install.sh --quiet --preset reatooled --profile overlay`, reloads themes, triggers SWS AutoColor and syncs ReaPack automatically — no manual terminal instructions required.
- **ReaFull Hub — Redesigned 4-tab console**: Doctor & Health (live audio driver/latency telemetry, SWS/ReaPack status), Modules & Presets (interactive component selector with quick presets), Workflow & Themes (instant live theme switcher + PT-mode shortcuts), System Settings (profile integration, autostart toggle, documentation links).
- **Instant theme switcher** in Workflow tab: applies any ReaFull theme live inside REAPER without restart using `reaper.OpenColorThemeFile`.

### Changed
- **SWS AutoColor rules preserved across ReaTooled preset**: `sws_autocolor` component is now included in the `reatooled` and `pro-tools` presets, ensuring ReArtist's 317+ color/icon rules are not overwritten by ReaTooled workflow settings.
- **Pro Tools layout fix**: removed non-standard `layout_tcp=1 TCP竖` from `reaper-protools.template.ini`; replaced with `layout_tcp=A` to maintain clean ReArtist theme layout.
- **Emoji-free codebase**: all emoji characters removed from Lua scripts, Python scripts, shell scripts, and INI configs across the entire repository.
- Asset tarball version bumped to `reafull-assets-v2026.3.2.tar.gz` (SHA-256: `6362aeec5b9b69dd2069c81b91fe946abbc4c32dddae61db7122d1ac459198b9`).

### Fixed
- **Installer branding enforcement** (`install.py`): the `themes` component now explicitly enforces `splashimage`, `lastthemefn5`, `splash`, `splash2`, and `splashfast` in the merged `reaper.ini`, overriding stale values from previous themes or installations.
- **Asset fallback resolution** (`install.py`): `deploy_components` now resolves missing asset paths through `assets/branding/`, `assets/`, and `docs/` candidates.

---

## [2026.3.0] - 2026-08-18

### Security
- Pinned the published asset SHA-256 and made every remote download fail closed when no checksum is configured.
- Added CI gates for release integrity and removed unsafe `curl | bash` guidance from the in-DAW updater.

### Fixed
- Closed the deep production audit with strict post-install verification, explicit extension selection, and REAPER-process protection.
- Added automated license and attribution inventory checks to CI.

### Added
- **ReaFull Hub** (`ReaFull_Hub.lua`): modular in-DAW catalog with installed-state detection, component selection, release access, configuration folder access, ReaPack sync, and safe installation guidance.

---

## [2026.2.0] - 2026-08-18

### Added
- **StripTease Modular Channel Strip Engine**:
  - Embedded MCP channel strip suite with physical knobs, switches, and real-time Gain Reduction needle VU meters.
  - Background system script `StripTease System.lua` for Direct Link parameter binding, palette syncing, and preset management.
  - 12 pre-configured SSL, UAD, Vertigo, and mastering `.RfxChain` files.
  - Registered upstream repository in `reapack.ini` for continuous updates.
- **In-DAW Auto-Update Engine (`ReaFull_Updater.lua` & `__startup.lua`)**:
  - Background non-blocking 24h release check via GitHub API.
  - One-click safe update and backup application from within REAPER.
- **Automated Native Extension Retrieval & Zero-Friction Python**:
  - Auto-retrieval of SWS Extension and ReaPack Linux x86_64 binaries directly to `UserPlugins/`.
  - Auto-configuration of `libpython3` in `reaper.ini` for seamless ReaScript Python integration.
  - Multi-distribution package detection helper in `install.sh`.
- **Core Suite Profile (`--preset core`)**:
  - Standalone core studio profile under 700MB (~668MB), optimizing initial download and deployment.
  - Interactive selector menu command `k` / `core` for instant selection.
- **Enhanced Safe Overlay Protection**:
  - Non-destructive protection extended across all user `.ini` configurations (`sws-autocoloricon.ini`, `S&M.ini`, `reaper-extstate.ini`, `reaper-fxfolders.ini`, `reaper-defpresets.ini`, etc.).
  - Preserves user custom settings and creates `.reafull` reference copies.
- **Target Aliases & Resolution**:
  - Added support for `--target native` and `--target flatpak`.
- **Config Templates Validation Mode**:
  - Added template directory sanity gate to `scripts/verify_installation.py` (`--templates`).
- **Comprehensive Legal Disclosures**:
  - Exhaustive updates to `NOTICE.md` and `THIRD_PARTY.md` covering all community DSP suites, ReaTeam scripts, and font licenses.

### Changed
- **CI Test Pipeline**:
  - Added automated steps for templates verification, dry-run simulation, real core deployment, and overlay non-destructive testing.
- **Installer Wrapper (`install.sh`)**:
  - Fixed TTY reconnection in non-interactive / CI / piped environments.

---

## [2026.1.0] - 2026-08-17

### Added
- **Non-Destructive Installation Profile (`--profile overlay`)**:
  - Preserves intact user keyboard shortcuts (`reaper-kb.ini`), mouse modifiers (`reaper-mouse.ini`), and existing menus.
  - Smart merge of ReaPack repositories (`reapack.ini`), adding community repositories without deleting existing user ones.
- **ReaFull Analog FX & Digital FX Suite (JSFX)**:
  - Full analog console: `SolidBus`, `DisTres-C`, `Pulse-EQ`, `Fat-Tape`, `FET-76`, `Opto-2A`, `Vari-Mu`, `Tube-Pre`, `Sum-Desk`.
  - Surgical digital tools: `D-DynEQ`, `D-EQ`, `D-Comp`, `D-MSComp`, `D-Limit`, `D-Meter` (LUFS EBU R128), `T-FFT`.
- **Health Verification Engine (`scripts/verify_installation.py`)**:
  - Automated post-installation check of POSIX paths, themes, plugins, templates, and fonts.
- **Uninstaller & Backup Manager (`uninstall.sh`)**:
  - Automatic support for Native and Flatpak REAPER.
  - Menu to restore previous backups, uninstall ReaFull components, or purge old backups.
- **Legal Framework & Attributions**:
  - `NOTICE.md` and `THIRD_PARTY.md` with exhaustive license breakdown (MIT, GPL-3.0, LGPL-3.0, Apache 2.0, SIL OFL).
- **Continuous Integration (CI)**:
  - GitHub Actions workflow (`.github/workflows/ci.yml`) for path linting, syntax compilation, and automated installation tests.

### Changed
- **Full Template Sanitization**:
  - Removed all absolute Windows paths (`C:\`, `J:\`, `F:\`, etc.), recent projects, and personal session data from `config_templates/`.
  - Normalized all path separators to `/`.
- **Repository Optimization**:
  - Removed duplicate JSFX and ReArtist theme tree, reducing asset size from 2.1 GB to ~858 MB.
  - Removed redundant `Data/Grooves/` copy.
- **ReaFull Manager In-DAW (`ReaFull_Updater.lua`)**:
  - Disabled blind background runs without backup. Safe interface to query GitHub releases, sync ReaPack, and reload views.
- **Startup Script (`assets/Scripts/__startup.lua`)**:
  - Configurable toggles for auxiliary tools (`ENABLE_ADAPTIVE_GRID`, `ENABLE_LIL_CHORDBOX`, `ENABLE_GRIDBOX`).

### Removed
- Unnecessary Windows binaries (`7za.exe`, `curl.exe`, Windows `ogler.clap` DLL).
- Debug session logs (`HeDaScripts Manager.log`) and ReaImGui window `.ini` caches.
- Cockos copyrighted manuals, replaced with links to official online documentation.
