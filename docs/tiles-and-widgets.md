# Fill a tile with a stock widget

[Українською](tiles-and-widgets.uk.md)

C++ side: `nbte/c/nbte_pad.hpp` (`nbte::PadRow`), one row of cells for a stock pad widget; the recipe and the list of
widgets are in the file header, the example is [weather](https://github.com/nbte-online/nbte-weather). Parameters of
the firmware widgets:
`padspec/padspec.py` in [nbte-devtools](https://github.com/nbte-online/nbte-devtools).

1. In `apps/weather/res/Weather.xml`, pad 950 selects `LT_Table_ID6L_Com_Pad_NoCall` via `widgetName`.
   The generator ignores `layoutType`.
2. Map model 96 (`raListModel`, `CustomMapping`) to widget parameters. Use existing TextDB IDs for string defaults.
   An unknown key breaks the pad. Send one row in column order. Give each pad its own models.
3. Select it in Options > Contents of main menu. Until then the stock content stays. The UUID preserves the
   selection across HMI restarts. To add a [separate card](home-screen.md), declare the pad in `nbtapp.ini`.

Preview long names from the workspace root with `apps/weather/tools/tile_preview.py`.
Check the real layout with `tile_review.py` in the emulator.

```bash
python3 apps/weather/tools/tile_preview.py names
```

- `nbte.tilesim`, `nbte.tilesim.preview` — `tilesim/tilesim.py draw WIDGET Param=...`
  ([nbte-devtools](https://github.com/nbte-online/nbte-devtools)); `preview.main(...)` for an app — Host pre-render
  of a main-menu tile (about 1 s, no emulator): background from a real frame, the HMI font, measured layouts of 5
  stock widgets; state sheets of an app from its templates
- `nbte.png` — A minimal PNG encoder and crop, stdlib only
- `nbte.lineicon` — Menu-row icons in the stock ID6 look (white outline, 48 px) for an app's image DB and
  `<entryButton imageModel>`

## Source files

- [c/nbte_pad.hpp](../nbte/c/nbte_pad.hpp)
- [tilesim/__init__.py](../nbte/tilesim/__init__.py)
- [tilesim/preview.py](../nbte/tilesim/preview.py)
- [png.py](../nbte/png.py)
- [lineicon.py](../nbte/lineicon.py)

[SDK documentation by topic](README.md)
