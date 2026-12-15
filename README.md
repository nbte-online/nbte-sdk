# nbte-sdk

Українською: [README.uk.md](README.uk.md)

![Home screen of the head unit: the stock Media card next to our Apps and Weather cards](docs/img/home-cards.png)

*Home screen in the emulator: Media is stock, Apps (with its count of waiting actions) and Weather are cards built with this SDK.*

For AI coding agents: [AGENTS.md](AGENTS.md) (rules, layout, common tasks, house style).

SDK for your own apps on the BMW NBT Evo head unit (ID6): draw your own UI, read vehicle data, reach the internet, show
your own content on the instrument cluster and the HUD. It also holds the emulator client, so all of this can be tested
without a car. Non-commercial project. We do not copy other people's code; the sources of knowledge are listed at the
bottom.

One package, two languages:

| Part | Where | What it is |
|---|---|---|
| Python | `nbte/` | The `nbte` package (stdlib only, Python 3.10+) and the `nbte` command. |
| C/C++ | `nbte/c/` | Headers, start-up code, a minimal libc and `qnx-build.sh`: builds for QNX 6.5 ARM with plain clang + lld, no QNX SDP. Shipped inside the pip package. |
| Native tools | `native/` | `qfetch`: send one file to the head unit over TCP when there is no SSH/SFTP. `hudsend`: send HUDTerminal messages (cluster / HUD) over MOST from the head unit; HudTach and PlayNav ship it. |
| Tests | `tests/` | Host tests; no car and no emulator needed. |

```bash
python3 -m pip install .                     # gives the nbte module and the nbte command
nbte version
python3 -m unittest discover -s tests        # no car, no emulator
python3 -m nbte.nav hudsend right 150 m 6wa  # command line for the head unit: an arrow on the 6WA cluster
```

## Minimal application

A whole HMI plugin: a "Minimal" row in My Vehicle > Apps opens a screen whose button counts presses.
[`examples/minimal/src/minimal_app.cpp`](examples/minimal/src/minimal_app.cpp):

```cpp
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

bool onPress(const bmw::Parcel&) {
    static unsigned presses;
    char text[64];
    snprintf(text, sizeof text, "Pressed %u times", ++presses);
    nbte::app()->updateModel(31, text);          // raDataModel 31, shown by a label
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, 21, &onPress);           // raAction 21, sent by the button
    app->updateModel(31, "Hello from Minimal");
    return true;
}

NBTE_OPEN_SCREEN(nbte::app(), 60)                // the Apps list opens the screen: <focusEvent id="60">
NBTE_PLUGIN("Minimal", &start, 0)
```

The screen itself is described in [`res/Minimal.xml`](examples/minimal/res/Minimal.xml), next to
[`Minimal.manifest`](examples/minimal/res/Minimal.manifest), [`nbtapp.ini`](examples/minimal/res/nbtapp.ini) and
[`build.sh`](examples/minimal/build.sh). [`nbte/c/nbte_plugin.hpp`](nbte/c/nbte_plugin.hpp) hides the plugin entry
point and gives the log, handlers and timers. One example per feature (timer, own drawing, …):
[`examples/`](examples/README.md).

## Related repositories

| Repository | Why you want it |
|---|---|
| [nbte-devtools](https://github.com/nbte-online/nbte-devtools) | **Recommended next to the SDK.** Tile simulator (draws a main-menu tile on the PC in about a second), the stock widget spec reader, `hmictl` (reload one plugin in the live HMI) and `otftrace` (HMI tracing), HMI driving and crash hunting in the emulator. |
| [nbte-emulator](https://github.com/nbte-online/nbte-emulator) | Runs the NBT Evo HMI in QEMU, so an app can be tested without a car. Works from the `psdzdata` folder of an E-Sys / ISTA installation or from your own unit's firmware dump (neither is included). `nbte.emu` (below) is its client. |
| [nbte-installer](https://github.com/nbte-online/nbte-installer) | App Installer for car owners: installs apps over SSH with backup, sha256 check and rollback. |
| App repositories | Working examples of everything below, one repository per app: [apps-menu](https://github.com/nbte-online/nbte-apps-menu), [deck](https://github.com/nbte-online/nbte-deck), [heroswap](https://github.com/nbte-online/nbte-heroswap), [hudtach](https://github.com/nbte-online/nbte-hudtach), [netlink](https://github.com/nbte-online/nbte-netlink), [playnav](https://github.com/nbte-online/nbte-playnav), [rcbridge](https://github.com/nbte-online/nbte-rcbridge), [rcdash](https://github.com/nbte-online/nbte-rcdash), [uilab](https://github.com/nbte-online/nbte-uilab), [weather](https://github.com/nbte-online/nbte-weather). |

Every app repository carries a copy of this SDK in `vendor/nbte`, so it builds on its own.

The owner opens SSH on the head unit. The SDK does not touch BMW signatures, FSC codes or keys. Everything that writes
to a car keeps the rule "backup → write → sha256 read-back → rollback".

## C/C++ side (`nbte/c/`)

| File | What it is |
|---|---|
| `qnx-build.sh` | Functions `qnx_exe OUT SRC…` and `qnx_plugin OUT SONAME SRC…`. Use it with `source`. |
| `bmw_pluginapp.hpp` | Declarations of the part of BMW's RHMI framework that plugins use. Declarations only. |
| `qnxmini.h`, `crt0.S`, `aeabi.c` | The minimum of QNX libc, start-up code, arithmetic helpers. |
| `nbte_plugin.hpp` | The plugin entry point in one macro (`NBTE_PLUGIN`), plus log, action / screen handlers, timers, PNG to an image. |
| `nbte_bus.hpp` | nbus: calls between our modules. |
| `nbte_pad.hpp` | Content of a main-menu tile. |
| `nbte_tilestate.hpp` | Which home tile draws the plugin pads (runtime patch of the running HMI). |
| `nbte_draw.h`, `nbte_draw.c` | Our own 2D drawing + PNG encoder. No libc, no float. |
| `nbte_ttf.h`, `nbte_ttf.c` | TrueType text on an `NbteCanvas`: integer rasterizer, glyph cache. The font is read from the unit at run time, never shipped. |
| `nbte_screen.h`, `nbte_screen.c` | Own full-screen window over the HMI (UI level 3): every custom interface draws through it. QNX only. |
| `nbte_dev.hpp` | Hooks for reviewing screens from the host (emulator only). |
| `nbte_apps.hpp` | One of our apps opens the screen of another (the "Apps" list). |
| `nbte_gps.h`, `nbte_gps_cds.hpp` | The car's GPS position in RAM (`/dev/shmem/nbte/gps`): one plugin publishes, any app reads (with the map's town). |
| `nbte_drive.h`, `nbte_drive_cds.hpp` | The driving mode (COMFORT / SPORT / ECO PRO) in RAM (`/dev/shmem/nbte/drive`), same pattern. |
| `header_probe.cpp` | A probe plugin that touches every declaration of the header; `python3 -m nbte.check_symbols` builds it. |

`python3 -m nbte.check_symbols [PLUGIN…]` checks that every symbol a plugin imports exists in the firmware libraries.
The toolchain (clang, lld) is looked up in `nbte/c/.toolchain` or through `QNX_LLVM_BIN`.

## Four areas

| Area | What exists | Where |
|---|---|---|
| **Own UI in iDrive** (stock widgets and own drawing) | HMI plugins: an entry in My Vehicle / ConnectedDrive, own screens | `nbte/c` (`bmw_pluginapp.hpp`, `qnx-build.sh`), [heroswap](https://github.com/nbte-online/nbte-heroswap), [netlink](https://github.com/nbte-online/nbte-netlink), [deck](https://github.com/nbte-online/nbte-deck), [weather](https://github.com/nbte-online/nbte-weather) |
| **Vehicle data** | 6WB PDU slots (clock, odometer, temperature, gear), 236 incoming cluster messages, GPS position from the head unit, OBD through the gateway (read-only) | [rcbridge](https://github.com/nbte-online/nbte-rcbridge) (OBD through the gateway), [rcdash](https://github.com/nbte-online/nbte-rcdash) (RaceChrono data on a tile), [weather](https://github.com/nbte-online/nbte-weather) (GPS position of the head unit) |
| **Internet** | en5 (ASIX USB Ethernet), BT PAN from a phone (PANU), network check in NetLink | [netlink](https://github.com/nbte-online/nbte-netlink) |
| **Cluster and HUD** | Own navigation hints (arrow + distance) on the 6WB cluster, the 6WB HUD and the 6WA; the cluster firmware draws them itself through MOST HUDTerminal | `nbte.hudterm`, `nbte.nav`, [hudsend](native/hudsend), [playnav](https://github.com/nbte-online/nbte-playnav) |

## The `nbte` package

The modules for the car are pure logic with no I/O. They work both on a PC and inside the installer.

| Module | What it does |
|---|---|
| `nbte.iap2` | iAP2 route guidance (CarPlay): turns the phone's stream into hints for `nbte.nav`; a synthetic drive for tests; its C twin is in [playnav](https://github.com/nbte-online/nbte-playnav), tables for it come from `python3 -m nbte.nav c-header` |
| `nbte.hudterm` | The HUDTerminal protocol (FBlock 0x82): instances, operation and function codes, the argument format of [hudsend](native/hudsend) (`INST:FKT[:OP]:HEX`) |
| `nbte.kilist` | A list on the 6WB cluster inside the rev counter (MOST FBlock 0xCA KIList): `window` (3 rows + cursor), `title` (two lines of text), `off`; verified in the emulator; [playnav](https://github.com/nbte-online/nbte-playnav) shows its media list there |
| `nbte.nav` | Navigation hints: arrows, profiles 6WB / 6WB-HUD / 6WA, show/hide sequences. CLI: `dump`, `hudsend`, `hudsend-hide` |
| `nbte.png` | A minimal PNG encoder and crop, stdlib only |
| `nbte.lineicon` | Menu-row icons in the stock ID6 look (white outline, 48 px) for an app's image DB and `<entryButton imageModel>` |
| `nbte.bus` | **nbus**, the single contract our modules use to talk to each other (below). Framing is pure logic; sockets and files are a thin I/O layer |

## Main-menu tile (pad)

C++ side: `nbte/c/nbte_pad.hpp` (`nbte::PadRow`), one row of cells for a stock pad widget; the recipe and the list of
widgets are in the file header, the example is [weather](https://github.com/nbte-online/nbte-weather). Parameters of the firmware widgets:
`padspec/padspec.py` in [nbte-devtools](https://github.com/nbte-online/nbte-devtools).

## An app in the "Apps" list instead of its own menu row

My Vehicle stays short: our apps without a natural home are opened from one list, the `Apps` app. The recipe is in
the header of `nbte/c/nbte_apps.hpp`: the app exports its main screen with `NBTE_OPEN_SCREEN(app, event)`, its XML
entry hooks to the stock main menu (`applicationType="Custom" insertStateID="3"`) so it has no row of its own, and its
`nbtapp.ini` says `title=...`, `apps_list=yes` and `requires=apps-menu`, so the installer puts `Apps` on first. `Apps`
finds the installed apps with `apps_list` itself (`nbte::listApps`): nothing in `Apps` changes for a new app. Another
caller can open an app with `nbte::openApp("Name")`. The SDK examples are listed this way.
Example and checks: [apps-menu](https://github.com/nbte-online/nbte-apps-menu). Verified in the emulator only, not yet on a car.

## A card of its own on the home screen

App Installer (Deck >= 1.6.14) adds up to four cards past the stock six on the home screen, and an app declares its
card in `nbtapp.ini`, one line per pad it offers:
`card=<card>|<pad id>|<variant>[|<file>:<key>]`, for example
`card=Weather|950|Weather|/dev/shmem/weather/current.txt:place`. Lines with the same `<card>` make one card;
`<variant>` is its row in Options > Contents of main menu (with Hide), and every declared pad is also offered for the
stock ConnectedDrive card. `<pad id>` is a `<pad>` of the app's XML, registered as for the ConnectedDrive tile. The
card title is `<card>`, or the value of `key=` in `<file>` when it is there and not empty (the weather card shows the
city). A press on the card opens the app (`NBTE_OPEN_SCREEN`). Deck reads the lines with `nbte::listCards`
(`nbte/c/nbte_apps.hpp`) and keeps which card is which in `/var/opt/nbtdeck/cards`, so a newly installed app never
moves a card. Examples: Weather, Apps, PlayNav. Verified in the emulator only, not yet on a car.

## Actions waiting

An app reports setup, permission, error or update actions in
`/var/opt/nbte/attention/<AppFolder>.txt`. Use the installed folder name (ASCII letters, digits, hyphen or
underscore). One writer per app writes `<AppFolder>.txt.tmp` and renames it over the file atomically.
Line 1 is a decimal count (0..99). Optional line 2 is a short English reason (up to 40 printable ASCII
characters). Separate lines with LF. Readers clamp counts, ignore malformed values and extra lines, and
treat zero or a missing file as cleared.

C/C++ (`nbte/c/nbte_attention.h`) offers `nbte_attention_set("Weather", 1, "Choose a city")`,
`nbte_attention_read(app, &count, reason, sizeof reason)` and `nbte_attention_clear(app)`.
Python (`nbte.attention`) offers `write(app, count, reason)`, `read(app)` returning `(count, reason)`,
`parse(text)` and `clear(app)`. Deck adds one for a newer catalog version, so omit that update from the count.
The Apps tile on the home screen shows the sum of these files for installed apps plus the updates Deck found
(Deck keeps that number in `/var/opt/nbtdeck/aa_updates`).

## nbus: communication between modules

`nbte.bus` (Python) + `nbte/c/nbte_bus.hpp` (C/C++) share one wire frame: 4 bytes of big-endian length, then JSON
`{"m":method,"a":args}` (request) / `{"ok":true,"r":...}` or `{"ok":false,"e":...}` (response). Two patterns:

- **call** (request/response): a short-lived TCP connection to `127.0.0.1:<port>`, one request → one response.
  `bus.call(port, method, args)` ↔ `bus.serve(handlers)`; in C, `nbus_call(...)`. For commands between processes.
- **state** (publish/subscribe of the last value): the producer atomically rewrites a file with one frame (one
  `write()` + `ftruncate`, **no** `rename()`, because `/dev/shmem` on QNX 6.5 does not have it); consumers read the
  current value. `bus.publish_state`/`read_state` ↔ `nbus_state_write`/`nbus_state_read`. For the latest status.

```bash
python3 -m unittest discover -s tests            # includes the bus tests (framing, loopback call, state, capabilities)
python3 -m unittest tests.test_nbus_interop      # C client <-> Python server, the same wire format
python3 -m nbte.bus echo-serve 50055 &           # manual check: a ping/echo endpoint
python3 -m nbte.bus call 50055 echo '{"x":1}'
```

### Capabilities: dependencies between modules

Each app states who needs whom in `res/nbtapp.ini` (`provides=` / `requires=` / `optional=`, comma-separated
capability names). The installer uses these fields to install dependencies and to warn
before removal. nbus gives the same at run time, with one rule: **the capability name is its nbus address**.

- A provider publishes the state file `/dev/shmem/nbte/<capability>` every cycle: `bus.provide(cap, args)` ↔
  `nbus_provide(cap, json)`. The `"ts"` field is added automatically.
- A consumer reads it: `bus.use(cap)` ↔ `nbus_use(cap, ...)`. On `None` / a negative code (no provider, nothing
  published yet, or the value is older than 120 s) it **degrades**: works without it or does the job itself. That is
  how an optional dependency works without crashes.
- `NBTE_CAPS` overrides the directory (tests, emulator). Manual check: `python3 -m nbte.bus use internet`.

The live example is `internet`. Not every app needs it, but one that declares `requires=internet` or
`optional=internet` gets access: NetLink (`provides=internet`) finds the io-pkt stack that currently has internet and
publishes `{"online","stack","dns","local_ip","public_ip","ts"}`. Weather takes that stack through
`nbus_internet_stack()` (stack `default` → no `SOCK`). Without NetLink, Weather does not go online and shows
"No internet (NetLink)". For `requires=internet` the installer installs NetLink as a dependency and separately shows
"needed on site: internet in the head unit".

On the head unit the message is sent by [hudsend](native/hudsend). It is a DSI client of `DSYSMOSTServer`; it
waits for the ResultAck itself and returns exit code 0 / 1 / 2 / 3.

```bash
python3 -m nbte.nav hudsend right 150 m both   # -> hudsend 0:220:0020 ... (paste on the head unit)
python3 -m nbte.nav hudsend-hide 6wa           # -> hudsend 0:204:000100
```

## Emulator developer tools: `nbte.emu`

For [nbte-emulator](https://github.com/nbte-online/nbte-emulator) only (the head unit + the 6WB cluster in QEMU); never used on a car. Read-only: breakpoints, reading registers and memory,
single-step. We never write registers or call functions in the guest. The module refuses to trace address 0x804BD1F4.

| Module | CLI | What it does |
|---|---|---|
| `nbte.emu.runs` | `python3 -m nbte.emu.runs` | Live run directories of the head unit and the 6WB, URLs of kombi-sim and idrive-web |
| `nbte.emu.frames` | `cluster\|hud\|hmi\|nav [OUT.png]`, `6wb cluster\|hud [OUT.png]` | A display frame from idrive-web as PNG (`nav` = centre of the cluster); `6wb` takes it straight from the 6WB's QEMU. Cluster and HUD are what the real 6WB firmware draws, so HUD apps are checked as on the car (kombi-sim's `/hud` page is only a drawing) |
| `nbte.emu.guest` | `enable`, `run CMD`, `upload LOCAL REMOTE` | Head-unit shell: inetd through the serial shell + hostfwd 2222, then ssh |
| `nbte.emu.gdb` | `break TIMEOUT ADDR...`, `trace SECONDS ADDR...` | Read-only gdbstub of the live 6WB through QMP |
| `nbte.emu.qmp` | (library) | One QMP or human monitor command to a running QEMU; every tool uses it |
| `nbte.emu.gss` | `dis`, `sym`, `addr`, `xref`, `dref`, `str` | Static analysis of the 6WB firmware (symbols from the image itself, llvm-mc) |
| `nbte.emu.sixwb` | `hudgate`, `read ADDR N` | RAM of the live 6WB (vehicle.ram): inputs of the navigation HUD gate |
| `nbte.emu.tiles` | library (`review`, `show`, `bring`) | Review of main-menu tiles: state into the guest → tile PNG / sheet / comparison with a reference; `bring` finds the tile and selects the pad itself |
| `nbte.emu.screens` | library (`review`, `text_review`, `menu_review`) | Review of an app's own screens (an app without idle polling goes through the menu, `menu_review`): state into the guest → the app opens the screen from a request file (`nbte/c/nbte_dev.hpp`) → PNG sheet / comparison with a reference |
| `nbte.labels` | `python3 -m nbte.labels apps/*/res/*.xml`; `width`, `fits`, `clipped`, `hidden_rows`, `repeated_ids` | Host check of an app's screen XML (no emulator, instant): label texts the screen would cut (658 px of room in the 40 px HMI font, glyph widths measured once from the firmware font into a local `work/fonts/label-advances.json`, not shipped), rows below the 6th that cannot be scrolled to (a label takes no focus; one more row is visible after the last button), and component ids used twice (the HMI crashes when the plugin unloads). `nbte dev` runs it as its first step |
| `nbte.emu.menu` | `python3 -m nbte.emu.menu KEY ENTRY... [--out FILE.png]`, class `Walker` | Walks the HMI menu by position without races: the list is scrolled to the top, every step waits for the screen to change; a screenshot at the end |
| `nbte.tilesim`, `nbte.tilesim.preview` | `tilesim/tilesim.py draw WIDGET Param=...` ([nbte-devtools](https://github.com/nbte-online/nbte-devtools)); `preview.main(...)` for an app | Host pre-render of a main-menu tile (~1 s, no emulator): background from a real frame, the HMI font, measured layouts of 5 stock widgets; state sheets of an app from its templates |

Run from the `sdk` directory (or after `pip install .`, or with `PYTHONPATH=<path to sdk>`). Paths can be overridden
with environment variables: `IDRIVE_RUNS`, `NBTE_BIMMULATOR`, `NBTE_IDRIVE_WEB`, `IDRIVE_SERIAL0_SOCKET`,
`NBTE_GSS_IMAGE`, `NBTE_LLVM_MC`, `NBTE_GUEST_SSH_PORT`.

The full cycle of a hint in the emulator, from the head unit to the cluster:

```bash
python3 -m nbte.emu.guest enable
python3 -m nbte.emu.guest upload native/hudsend/build/hudsend /dev/shmem/hudsend   # built by native/hudsend/build.sh
python3 -m nbte.emu.guest run "/dev/shmem/$(python3 -m nbte.nav hudsend right 150 m both)"
python3 -m nbte.emu.frames nav nav.png
```

## Who uses it

- Every app repository (above): the C side through `vendor/nbte/c`, host tests through `vendor/nbte`.
- [nbte-installer](https://github.com/nbte-online/nbte-installer): `nbte.install` and the package format.
- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) and [nbte-emulator](https://github.com/nbte-online/nbte-emulator): `nbte.emu`, `nbte.tilesim`, `nbte.pad`.
  The emulator's cluster transports (MOST ring, kombi-sim HTTP) are built on `nbte.nav`; the path to the SDK is set
  with `NBTE_FRAMEWORK`.

## Credits and sources of knowledge

The HUDTerminal protocol comes from public research by st1ng, PirouetteFlip, Sq00ky, JayJay3071 and andytrofimov.
The structure of HMI plugins comes from ID6Term. The emulator is bimmulator.
The licences of these projects (PolyForm Noncommercial / no licence) do not allow copying code, so we do not copy it:
we take only facts and write our own implementation.

## Licence

MIT (see LICENSE): use it, change it, ship apps built with it, commercial ones too. Keep the copyright notice.
