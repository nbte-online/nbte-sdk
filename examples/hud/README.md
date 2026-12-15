# Hud

[Українською](README.uk.md)

![Hud in the emulator](screenshot.png)

![The arrow on the emulated HUD](hud-frame.png)

From the repository root run `bash sdk/examples/hud/build.sh`. Install the whole
`sdk/examples/hud/build/Hud-package` folder as `Hud` alongside Apps. Keep `hudsend` beside the plugin.

With the vehicle parked and route guidance off, open **Apps → Hud**. The 6WB HUD must have navigation
enabled and selected. **Show arrow** draws a right turn in 150 m. Press **Hide** before leaving the screen.
An acknowledgement confirms delivery, even if the display settings prevent the arrow from appearing.

The [plugin](src/hud_app.cpp) polls the child with nonblocking waitpid. HmiMain3D reaps its children itself,
so inside the HMI the label usually shows **hudsend: finished**: the child is gone and its exit code with it.
When waitpid does get the code, the label reports 0 for success, 1 for an error reply, 2 for setup failure or
3 for timeout. Launch failures appear separately. A plugin that needs the result reads it another way: a file
or an nbus call.

To reproduce the arguments from [the HUDTerminal format](../../nbte/hudterm.py), run these commands from `sdk`.

```sh
python3 -m nbte.nav hudsend right 150 m hud
python3 -m nbte.nav hudsend-hide hud
```
