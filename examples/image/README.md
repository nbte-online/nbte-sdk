# Image

[Українською](README.uk.md)

![Image in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/Image-package`.
After installation, open My Vehicle > Apps > Image.

Press **Next step** to move the white needle and extend the blue arc.
The reading starts at `0 / 8`. Press once more after `8 / 8` to return to zero.

`nbte::onAction` registers the button handler. Each press redraws the gauge with `nbte_arc`,
`nbte_needle` and `nbte_text`. `nbte_png_encode` encodes the canvas and `nbte::showPng` displays it.

[SDK guide](../../README.md)
