# nbte-sdk

Українською: [README.uk.md](README.uk.md)

![Home screen of the head unit: the stock Media card next to our Apps and Weather cards](docs/img/home-cards.png)

*Home screen in the emulator: Media is stock, Apps (with its count of waiting actions) and Weather are cards built
with this SDK.*

For AI coding agents: [AGENTS.md](AGENTS.md) (rules, layout, common tasks, house style).

SDK for your own apps on the BMW NBT Evo head unit (ID6): draw your own UI, read vehicle data, reach the internet, show
your own content on the instrument cluster and the HUD. It also holds the emulator client, so all of this can be tested
without a car. Non-commercial project. We do not copy other people's code; the sources of knowledge are listed at the
bottom.

One package, two languages:

- Python — `nbte/` — The `nbte` package (stdlib only, Python 3.10+) and the `nbte` command.
- C/C++ — `nbte/c/` — Headers, start-up code, a minimal libc and `qnx-build.sh`: builds for QNX 6.5 ARM with plain
  clang + lld, no QNX SDP. Shipped inside the pip package.
- Native tools — `native/` — `qfetch`: send one file to the head unit over TCP when there is no SSH/SFTP. `hudsend`:
  send HUDTerminal messages (cluster / HUD) over MOST from the head unit; HudTach and PlayNav ship it.
- Tests — `tests/` — Host tests; no car and no emulator needed.

```bash
python3 -m pip install .                     # gives the nbte module and the nbte command
nbte version
python3 -m unittest discover -s tests        # no car, no emulator
python3 -m nbte.nav hudsend right 150 m 6wa  # command line for the head unit: an arrow on the 6WA cluster
```

## Status (2026-12-20)

- Works on the car: hints and pictures on the 6WA cluster and the HUD (HUDTerminal), gear and rpm from the car's
  data, a picture on an HMI screen changed by the app (`updateModel(Image)`).
- Not yet on the car: own screens in the native iDrive lists.

## [SDK documentation by topic](docs/README.md)

- [Build an app and register its plugin](docs/app-and-plugin.md)
- [Fill a tile with a stock widget](docs/tiles-and-widgets.md)
- [Define and open HMI screens](docs/hmi-states.md)
- [Run code on the HMI thread and patch tiles](docs/runtime-patches.md)
- [Add home screen cards and report pending actions](docs/home-screen.md)
- [Read vehicle data and exchange messages over nbus](docs/car-data.md)
- [Show navigation and media on the HUD and cluster](docs/hud-and-cluster.md)
- [Test on the host and in the emulator](docs/emulator-and-tools.md)
- [Write a web app: a page, a script and car data](docs/web-apps.md)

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

- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) — **Recommended next to the SDK.** Tile simulator
  (draws a main-menu tile on the PC in about a second), the stock widget spec reader, `hmictl` (reload one plugin in
  the live HMI) and `otftrace` (HMI tracing), HMI driving and crash hunting in the emulator.
- [nbte-emulator](https://github.com/nbte-online/nbte-emulator) — Runs the NBT Evo HMI in QEMU, so an app can be
  tested without a car. Works from the `psdzdata` folder of an E-Sys / ISTA installation or from your own unit's
  firmware dump (neither is included). `nbte.emu` is its client.
- [nbte-installer](https://github.com/nbte-online/nbte-installer) — App Installer for car owners: installs apps over
  SSH with backup, sha256 check and rollback.
- App repositories — Working examples of these features, one repository per app:
  [apps-menu](https://github.com/nbte-online/nbte-apps-menu), [deck](https://github.com/nbte-online/nbte-deck),
  [enginemon](https://github.com/nbte-online/nbte-enginemon),
  [heroswap](https://github.com/nbte-online/nbte-heroswap), [hudtach](https://github.com/nbte-online/nbte-hudtach),
  [netlink](https://github.com/nbte-online/nbte-netlink), [playnav](https://github.com/nbte-online/nbte-playnav),
  [rcbridge](https://github.com/nbte-online/nbte-rcbridge), [rcdash](https://github.com/nbte-online/nbte-rcdash),
  [uilab](https://github.com/nbte-online/nbte-uilab), [weather](https://github.com/nbte-online/nbte-weather).

Every app repository carries a copy of this SDK in `vendor/nbte`, so it builds on its own.

The owner opens SSH on the head unit. The SDK does not touch BMW signatures, FSC codes or keys. Everything that writes
to a car keeps the rule "backup → write → sha256 read-back → rollback".

## Credits and sources of knowledge

The HUDTerminal protocol comes from public research by st1ng, PirouetteFlip, Sq00ky, JayJay3071 and andytrofimov.
The structure of HMI plugins comes from ID6Term. The emulator is bimmulator.
The licences of these projects (PolyForm Noncommercial / no licence) do not allow copying code, so we do not copy it:
we take only facts and write our own implementation.

## Licence

MIT (see LICENSE): use it, change it, ship apps built with it, commercial ones too. Keep the copyright notice.

## Contact

Questions, ideas, bug reports: info@nbte.online. Install the apps on your car: [nbte.online](https://nbte.online).
