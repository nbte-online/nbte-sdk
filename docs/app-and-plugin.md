# Build an app and register its plugin

[Українською](app-and-plugin.uk.md)

Start with [Minimal](../examples/minimal/src/minimal_app.cpp). Its button counts presses.

1. Keep the plugin entry point in `src/minimal_app.cpp` and the screen, manifest and settings in
   [res](../examples/minimal/res). Match the action and model IDs to [the XML](hmi-states.md).
2. Run `bash examples/minimal/build.sh` from `sdk/`. The script stages `Minimal`, `Minimal.xml`,
   `Minimal.manifest` and `nbtapp.ini` together in `examples/minimal/build/Minimal-package`.
3. Open My Vehicle > Apps > Minimal. Press the button to update the label.

From [examples/minimal/build.sh](../examples/minimal/build.sh), after setting `SDK` and creating `build/`

```bash
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Minimal libMinimal.so src/minimal_app.cpp
```

- `qnx-build.sh` — Functions `qnx_exe OUT SRC…` and `qnx_plugin OUT SONAME SRC…`. Use it with `source`.
- `bmw_pluginapp.hpp` — Declarations of the part of BMW's RHMI framework that plugins use. Declarations only.
- `qnxmini.h`, `crt0.S`, `aeabi.c` — The minimum of QNX libc, start-up code, arithmetic helpers.
- `nbte_plugin.hpp` — The plugin entry point in one macro (`NBTE_PLUGIN`), plus log, action / screen handlers,
  timers, PNG to an image.
- **Own UI in iDrive** (stock widgets and own drawing) — HMI plugins: an entry in My Vehicle / ConnectedDrive, own
  screens — `nbte/c` (`bmw_pluginapp.hpp`, `qnx-build.sh`),
  [heroswap](https://github.com/nbte-online/nbte-heroswap), [netlink](https://github.com/nbte-online/nbte-netlink),
  [deck](https://github.com/nbte-online/nbte-deck), [weather](https://github.com/nbte-online/nbte-weather)

The toolchain (clang, lld) is looked up in `nbte/c/.toolchain` or through `QNX_LLVM_BIN`.

## An app in the "Apps" list instead of its own menu row

My Vehicle stays short: our apps without a natural home are opened from one list, the `Apps` app. The recipe is in
the header of `nbte/c/nbte_apps.hpp`: the app exports its main screen with `NBTE_OPEN_SCREEN(app, event)`, its XML
entry hooks to the stock main menu (`applicationType="Custom" insertStateID="3"`) so it has no row of its own, and its
`nbtapp.ini` says `title=...`, `apps_list=yes` and `requires=apps-menu`, so the installer puts `Apps` on first. `Apps`
finds the installed apps with `apps_list` itself (`nbte::listApps`): nothing in `Apps` changes for a new app. Another
caller can open an app with `nbte::openApp("Name")`. The SDK examples are listed this way.
Example and checks: [apps-menu](https://github.com/nbte-online/nbte-apps-menu). Verified in the emulator only, not
yet on a car.

An app that must also open on a unit without `Apps` (Themes does) hooks its entry to the ConnectedDrive apps menu
(`insertAfterFocusID="7514" insertStateID="50"`, an icon from `nbte.lineicon`), calls
`nbte::showEntryWithoutApps(app, 1)` in its start function (1 is the id of its `<entryButton>`) and names `apps-menu`
in `optional=`, not in `requires=`. The row is shown only while `Apps` is not installed; it is decided at the start of
the HMI.

## Source files

- [c/qnx-build.sh](../nbte/c/qnx-build.sh)
- [c/bmw_pluginapp.hpp](../nbte/c/bmw_pluginapp.hpp)
- [c/nbte_plugin.hpp](../nbte/c/nbte_plugin.hpp)
- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [c/nbte_power.h](../nbte/c/nbte_power.h): [background pace](background-load.md)

[SDK documentation by topic](README.md)
