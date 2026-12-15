# List

[Українською](README.uk.md)

![List in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/List-package`.
After installation, open My Vehicle > Apps > List.

Select **Item 3** from the eight rows. The label changes from `Pick an item` to `Picked: Item 3`.
Move **Slider** from its starting value of 50. The label shows the new value from 0 to 100.

`updateModel` fills the list at startup. The handler registered with `addHandlerWithMap` reads the row index.
`nbte::onAction` handles slider presses and changes. The handler reads the value with `readInt32`.

[SDK guide](../../README.md)
