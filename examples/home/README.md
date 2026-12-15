# Home

[Українською](README.uk.md)

![Home in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/Home-package`.
After installation, open My Vehicle > Apps > Home.

Keep `home-qnx` beside the plugin. The grid shows other apps from the Apps list.
Turn the controller to move the light frame between tiles. Press it to open the highlighted app.

`nbte::listApps` supplies the entries. A list of blank rows handles the controller through `nbte::onAction`.
`home-qnx` draws the grid over the HMI with `nbte_overlay_show`. The plugin calls `nbte::openApp` on a press.

[SDK guide](../../README.md)
