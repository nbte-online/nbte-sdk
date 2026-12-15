# Minimal

[Українською](README.uk.md)

![Minimal in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/Minimal-package`.
After installation, open My Vehicle > Apps > Minimal.

The label starts at `Hello from Minimal`. Press **Press me** twice.
The label changes to `Pressed 1 time`, then `Pressed 2 times`.

`nbte::onAction` connects the button to a handler that counts presses.
The handler calls `updateModel` to change the label and `nbte::log` to record the count.

[SDK guide](../../README.md)
