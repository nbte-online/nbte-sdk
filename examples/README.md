# SDK examples

Українською: [README.uk.md](README.uk.md)

Each folder is a complete app: source, the app XML, the manifest, `nbtapp.ini` and `build.sh`. Start from
[minimal](minimal), copy the folder, rename the four `Minimal` files and the name in `NBTE_PLUGIN(...)`, and give the
XML entry its own `entryButtonFocusID`. Every example is a row in the `Apps` list (My Vehicle > Apps), not in My
Vehicle itself: `apps_list=yes` in `nbtapp.ini`, `NBTE_OPEN_SCREEN` in the source (see `nbte/c/nbte_apps.hpp`).

| Example | What it shows | Files |
|---|---|---|
| [minimal](minimal/README.md) | A row in My Vehicle > Apps, a screen with a text and a button; the button press reaches the app, the app changes the text | [minimal_app.cpp](minimal/src/minimal_app.cpp), [Minimal.xml](minimal/res/Minimal.xml) |
| [timer](timer/README.md) | Work on the app thread later (`nbte::Timer`), screen shown / hidden (`nbte::onScreen`): a counter that runs only while its screen is on | [timer_app.cpp](timer/src/timer_app.cpp), [Timer.xml](timer/res/Timer.xml) |
| [attention](attention) | Add, clear and read actions waiting in Apps | [C++][att-src], [XML][att-xml] |
| [cardata](cardata) | Drive mode, speed, heading and GPS fix | [C++][car-src], [XML][car-xml] |
| [list](list/README.md) | A list the app fills at run time, a pressed row reaching the app, a slider (gauge) whose value the app reads | [C++][list-src], [XML][list-xml] |
| [image](image/README.md) | Own drawing in the HMI: a gauge drawn with `nbte_draw`, encoded to PNG and shown in an image component | [image_app.cpp](image/src/image_app.cpp), [Image.xml](image/res/Image.xml) |
| [bus](bus) | An HMI button calls a daemon over nbus. A timer reads its counter | [Bus][bus-app], [busd][bus-src] |
| [hud](hud/README.md) | Show a turn arrow and distance on the HUD with hudsend. Read its exit status | [Hud](hud/src/hud_app.cpp) |
| [clusterlist](clusterlist/README.md) | A list inside the 6WB rev counter (`nbte_kilist.h`), sent by hudsend from the plugin (`nbte_hudsend.hpp`) | [ClusterList](clusterlist/src/clusterlist_app.cpp) |
| [hello](hello/README.md) | A native QNX program (no HMI): the shape of an app's helper daemon | [hello.c](hello/hello.c) |
| [home](home/README.md) | An own home screen: a grid of tiles for the installed apps, drawn by a native program in its own window in place of the HMI (`nbte_overlay`); the plugin turns the knob into the focus and opens the pressed app (`nbte::listApps`, `nbte::openApp`) | [home_app.cpp](home/src/home_app.cpp), [home.c](home/src/home.c), [Home.xml](home/res/Home.xml) |
| [tile](tile/README.md) | A main-menu tile (pad) drawn by a stock widget (`nbte::PadRow`, `nbte_pad.hpp`), its row in Options > Contents of main menu, a touch that opens the app's screen, and a home-screen card of its own (`card=` in `nbtapp.ini`); TextDB / ImageDB archives from `res/make_db.py` | [tile_app.cpp](tile/src/tile_app.cpp), [Tile.xml](tile/res/Tile.xml), [make_db.py](tile/res/make_db.py) |
| [tachometer](tachometer/README.md) | A web app: a page with rpm, gear and speed from `nbte.js`, a list on the cluster, no plugin and no compiler ([web apps](../docs/web-apps.md)) | [tachometer.js](tachometer/Tachometer/tachometer.js), [index.html](tachometer/Tachometer/index.html) |

[att-src]: attention/src/attention_app.cpp
[att-xml]: attention/res/Attention.xml
[car-src]: cardata/src/cardata_app.cpp
[car-xml]: cardata/res/CarData.xml
[bus-app]: bus/src/bus_app.cpp
[bus-src]: bus/src/busd.c
[list-src]: list/src/list_app.cpp
[list-xml]: list/res/List.xml

Build one (needs the toolchain and the firmware libraries, see `nbte/c/qnx-build.sh`):

```bash
examples/minimal/build.sh              # -> examples/minimal/build/Minimal-package
```

The staged folder is an app folder like any other: install it in the emulator with
`devtools/nbtdev/nbt_dev.py deploy Minimal --from examples/minimal/build/Minimal-package --hot` (nbte-devtools), or on
a car with the App Installer. The app writes its log to `/dev/shmem/<Name>-app.log`.

`tests/test_examples.py` checks every example: source, XML, manifest and `nbtapp.ini` agree, and, where the toolchain
is installed, it builds and every imported symbol exists in the firmware.
