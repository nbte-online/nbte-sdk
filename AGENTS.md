# nbte-sdk: notes for AI coding agents

Read this before changing or using the SDK. People: start with [README.md](README.md); this file is the short,
rule-first version of it.

Monorepo orientation: the map and the ethical boundary are in [../CLAUDE.md](../CLAUDE.md); the doc router is
[../docs/README.md](../docs/README.md); decisions and their reasoning are in [../docs/decisions.md](../docs/decisions.md).

## What this is

SDK for own apps on the BMW NBT Evo head unit (ID5/ID6, QNX 6.5 ARM): HMI plugins with own screens, data on the
instrument cluster and HUD, an emulator client for testing without a car. Non-commercial.

## Rules that never bend

- Never generate, forge or patch FSC codes, the L5 key or BMW signatures; never automate opening SSH. The owner of
  the car opens SSH.
- Everything that writes to a car: backup, write, sha256 read-back, rollback on mismatch. No write without a backup.
- A tool marked **[emulator]** in the docs, and everything under `nbte/emu/`, is for the emulator only.
- BMW firmware files, fonts and shaders stay on the developer's machine: never into the repository or a release.
- No code copied from other projects. `nbte/c/bmw_pluginapp.hpp` holds declarations only.
- Python side: stdlib only (Pillow is optional, for `nbte.tilesim` pictures).
- Owner settings and switches live in `/var/opt/<app>/`, never only in the plugin folder or `/dev/shmem`; every wait
  has a timeout; nothing ships before the upgrade test passes. Full rules: [docs/app-state-and-updates.md](docs/app-state-and-updates.md).

## Layout

| Path | What it is |
|---|---|
| `nbte/` | Python package and the `nbte` command (`nbte/cli.py` lists every tool). |
| `nbte/emu/` | Client of a running emulator: guest shell, frames, menu walker, screen and tile reviews. |
| `nbte/c/` | C/C++ side: headers, start-up code, minimal libc, `qnx-build.sh` (clang + lld, no QNX SDP). |
| `native/` | Small programs that run on the head unit. |
| `tests/` | Host tests: no car, no emulator. |

Every Python module and every file in `nbte/c` opens with a comment that says what it is and how to call it: read
that header first, it is the reference. The apps live in their own repositories
(https://github.com/nbte-online/nbte-<app>, each with a copy of this SDK in `vendor/nbte`); developer tools are in
nbte-devtools, the emulator is nbte-emulator. In the nbte.online monorepo the SDK is `sdk/` next to `apps/<app>/`;
`nbte.workspace` finds that workspace (`NBTE_WORKSPACE`).

## Common tasks

| Task | How |
|---|---|
| Run the SDK tests | `python3 -m unittest discover -s tests` (from this folder) |
| Run all host tests of the workspace | `nbte test` or `python3 tools/test.py` in the workspace |
| One change in an app, emulator | `nbte dev <App>`: XML check, build, hot deploy, screen review, the app's tests |
| Build for the head unit | `source nbte/c/qnx-build.sh`, then `qnx_plugin OUT SONAME SRC...` or `qnx_exe OUT SRC...` |
| Check a plugin against the firmware | `python3 -m nbte.check_symbols PLUGIN` |
| Check an app's XML texts and rows | `nbte labels <App.xml>` |
| A command in the emulator guest | `python3 -m nbte.emu.guest run "<cmd>"` |
| Walk a menu path, emulator | `python3 -m nbte.emu.menu m 4 5 --out FILE.png` |
| One app opens another's screen | `NBTE_OPEN_SCREEN(app, event)` + `nbte::openApp("Name")`, see `nbte/c/nbte_apps.hpp` |
| Calls between own modules | nbus: `nbte/bus.py` and `nbte/c/nbte_bus.hpp` implement the same contract |

Prefer one final check over many screenshots: a review tool with `--check GOLDEN.png`, or a log line read through
`nbte.emu.guest`. An HMI restart takes minutes; batch changes before it.

## House style (checked by `tests/test_style.py`)

The full naming and layout rules for the SDK and the apps are in [docs/coding-standard.md](docs/coding-standard.md);
`nbte lint` checks them across the workspace.

- Comments and docs in English; each document has a Ukrainian pair `name.uk.md`. No Russian documents.
- Every module and class has a docstring; so does every public function of five lines or more.
- No unused imports, no function over 60 lines, no line over 120 characters, no path of one machine.
- Names say what the thing is; no abbreviations a newcomer has to decode. A comment explains why, not what.
- A new tool gets: a header with its usage, a host test where logic can run without the emulator, and a line in the
  tool list of the workspace (`docs/sdk-tools.md` and `docs/sdk-tools.uk.md` in the monorepo).
