# SDK examples

Українською: [README.uk.md](README.uk.md)

Each folder is a complete app: source, the app XML, the manifest, `nbtapp.ini` and `build.sh`. Start from
[minimal](minimal), copy the folder, rename the four `Minimal` files and the name in `NBTE_PLUGIN(...)`, and give the
XML entry its own `entryButtonFocusID`. Every example is a row in the `Apps` list (My Vehicle > Apps), not in My
Vehicle itself: `apps_list=yes` in `nbtapp.ini`, `NBTE_OPEN_SCREEN` in the source (see `nbte/c/nbte_apps.hpp`).

| Example | What it shows | Files |
|---|---|---|
| [minimal](minimal) | A row in My Vehicle > Apps, a screen with a text and a button; the button press reaches the app, the app changes the text | [minimal_app.cpp](minimal/src/minimal_app.cpp), [Minimal.xml](minimal/res/Minimal.xml) |
| [timer](timer) | Work on the app thread later (`nbte::Timer`), screen shown / hidden (`nbte::onScreen`): a counter that runs only while its screen is on | [timer_app.cpp](timer/src/timer_app.cpp), [Timer.xml](timer/res/Timer.xml) |
| [image](image) | Own drawing in the HMI: a gauge drawn with `nbte_draw`, encoded to PNG and shown in an image component | [image_app.cpp](image/src/image_app.cpp), [Image.xml](image/res/Image.xml) |
| [hello](hello) | A native QNX program (no HMI): the shape of an app's helper daemon | [hello.c](hello/hello.c) |

Build one (needs the toolchain and the firmware libraries, see `nbte/c/qnx-build.sh`):

```bash
examples/minimal/build.sh              # -> examples/minimal/build/Minimal-package
```

The staged folder is an app folder like any other: install it in the emulator with
`devtools/nbtdev/nbt_dev.py deploy Minimal --from examples/minimal/build/Minimal-package --hot` (nbte-devtools), or on
a car with the App Installer. The app writes its log to `/dev/shmem/<Name>-app.log`.

`tests/test_examples.py` checks every example: source, XML, manifest and `nbtapp.ini` agree, and, where the toolchain
is installed, it builds and every imported symbol exists in the firmware.

## Not yet an example

These work in the apps; until they get an example of their own, the app is the reference.

| Feature | Header / module | App |
|---|---|---|
| Main-menu tile (pad) | `nbte/c/nbte_pad.hpp` | [weather](https://github.com/nbte-online/nbte-weather) |
| One app opens another's screen | `nbte/c/nbte_apps.hpp` | [apps-menu](https://github.com/nbte-online/nbte-apps-menu) |
| Calls between own modules (nbus) | `nbte/bus.py`, `nbte/c/nbte_bus.hpp` | [netlink](https://github.com/nbte-online/nbte-netlink) |
| Lists, sliders, gauges, busy ring | `nbte/c/bmw_pluginapp.hpp` | [uilab](https://github.com/nbte-online/nbte-uilab) |
| Nav hints on the cluster and HUD | `nbte.nav`, `nbte.hudterm` | [hudsend](https://github.com/nbte-online/nbte-hudsend) |
| The cluster's list (KIList) | `nbte.kilist` | [playnav](https://github.com/nbte-online/nbte-playnav) |
