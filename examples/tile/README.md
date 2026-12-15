# Tile

[Українською](README.uk.md)

![Tile in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/Tile-package`.
After installation, open My Vehicle > Apps > Tile.

On the home screen, choose **Options > Contents of main menu > Tile (SDK example)**.
Tap the tile to open the same screen as the Apps entry. Each visit adds one to the `Opened:` count
on both the tile and the screen.

`nbte::onScreen` reports each visit. `nbte::PadRow::show` updates the tile and `updateModel` sets the label.

[SDK guide](../../README.md)
