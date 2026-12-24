# Tachometer

[Українською](README.uk.md)

![Tachometer in the emulator with test values](screenshot.png)

A web app: engine speed, gear, road speed and range on a page, without a plugin and without a compiler. The button
shows the speed and the gear as a list on the instrument cluster or the head-up display.

```sh
nbte web serve sdk/examples/tachometer/Tachometer      # on this computer, made-up car data
nbte web pack sdk/examples/tachometer/Tachometer       # Tachometer.nbtpkg
devtools/nbtdev/nbt_dev.py deploy Tachometer --from sdk/examples/tachometer/Tachometer --hot      # emulator
```

Open **Apps → Tachometer**; Browser with its engine must be installed. Guide: [web apps](../../docs/web-apps.md).

Checked in the emulator: opening from Apps, the controller, the list on the HUD, which goes away on leaving. The
emulator sends no changing rpm or speed, so the picture shows values written by hand. Not yet run on a car.
