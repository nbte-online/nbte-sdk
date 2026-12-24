# Define and open HMI screens

[Українською](hmi-states.uk.md)

In [Minimal.xml](../examples/minimal/res/Minimal.xml), `hmiStates` holds the screens.

1. Give `hmiState` 20 a title in `text`. Label 41 reads model 31. Button 42 sends action 21.
2. Target state 20 with `<focusEvent id="60" target="20" />`. Export the event once outside any namespace
   in [minimal_app.cpp](../examples/minimal/src/minimal_app.cpp).
3. From another plugin on the HMI thread call `nbte::openApp("Minimal")` with the installed folder name.
   Handle `false` if the app is missing or lacks the export.

```cpp
NBTE_OPEN_SCREEN(nbte::app(), 60)
```

An event whose target is a child state (one with `parentId`) does nothing, without a log line, until its parent
state has been shown once since the HMI started. Open the parent first and trigger the child's event when the parent
is on the screen. States directly under the app's main state open at once.

From `sdk/` run `nbte statepreview examples/minimal/res/Minimal.xml --state 20`.
Only the initial view is estimated. Lists take one placeholder row. Runtime models, scrolling and artwork are
absent. Without the optional image library you get a text outline.

- `nbte_roll.hpp` — Stock BMW roll picker (`editRoll` + `raRollModel`): columns turned with the controller, result
  on OK.
- `nbte_draw.h`, `nbte_draw.c` — Our own 2D drawing + PNG encoder. No libc, no float.
- `nbte_ttf.h`, `nbte_ttf.c` — TrueType text on an `NbteCanvas`: integer rasterizer, glyph cache. The font is read
  from the unit at run time, never shipped.
- `nbte_screen.h`, `nbte_screen.c` — Own full-screen window over the HMI (UI level 3): every custom interface draws
  through it. QNX only.

## Source files

- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [statepreview.py](../nbte/statepreview.py)
- [c/nbte_roll.hpp](../nbte/c/nbte_roll.hpp)
- [c/nbte_draw.h](../nbte/c/nbte_draw.h)
- [c/nbte_ttf.h](../nbte/c/nbte_ttf.h)
- [c/nbte_screen.h](../nbte/c/nbte_screen.h)

[SDK documentation by topic](README.md)
