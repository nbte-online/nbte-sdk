# Add home screen cards and report pending actions

[Українською](home-screen.uk.md)

Register [a pad](tiles-and-widgets.md), copy the pattern from `apps/weather/res/nbtapp.ini` and select
a variant in the menu.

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

## Pad manager

`CRhmiPadService` normally calls `CHmiPadManager` with ConnectedDrive state 2230.
From [nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp), show registered pad 750 once on Communication
without changing the ConnectedDrive selection.

```cpp
nbte::padShowInTile(750, 2162, log);
```

Zero means success, -1 means no service and -2 means the pad is unregistered.
`NBTE_HOME_TILE` declares one tile per plugin. Resolve `nbte_home_tile_v1` per handle and compose the menu
on the HMI thread. Keep strings and declarations alive and rebuild the registry before unloading any plugin.

- `nbte_tileinfo.h` — The live line of an app's Home tile in RAM (`/dev/shmem/nbte/tile/<App>`, expires): App
  Installer shows it after the name.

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

## Source files

- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [c/nbte_hometile.hpp](../nbte/c/nbte_hometile.hpp)
- [c/nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp)
- [c/nbte_tileinfo.h](../nbte/c/nbte_tileinfo.h)
- [c/nbte_attention.h](../nbte/c/nbte_attention.h)
- [attention.py](../nbte/attention.py)

[SDK documentation by topic](README.md)
