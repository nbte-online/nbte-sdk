# Themes: colours and pictures of the head unit

[Українською](themes.uk.md)

A theme is a folder with `theme.json` and PNG files. It names colours by their entry in the HMI colour registry and
pictures by **role** ("icon of the Media tile"), never by a path on the head unit. Which role is what on screen, its
size and how the roles were found: [theme-roles.md](../../docs/theme-roles.md).

```json
{
  "name": "Contour",
  "version": "1.0",
  "about": "Thin lines with one accent colour.",
  "marker": "#FFB000",
  "colours": {"Highlighted_Active": "#FFB000"},
  "pictures": {"icon.media": "#FFB000", "picture.cover": "amber/cover.png"},
  "variants": {"ice": {"colours": {"Highlighted_Active": "#78D6FF"}, "pictures": {"icon.media": "#78D6FF"}}}
}
```

A variant is laid over the base: what it does not name stays as in the base. Only `name` and one of `colours`,
`pictures` or `marker` are required, so a plain colour file is a theme too. `marker` colours the focus bar, its
arrows and light.

A picture is a file, or a colour. With a colour the installer takes the unit's own picture and paints it: the colour is
multiplied by the lightness of each pixel, the transparency stays. That is the best choice for the small icons beside
the titles: they keep the shapes the driver knows, and no BMW picture travels with the theme. It works for every role
except the two backgrounds.

## Make one

1. `nbte theme new FOLDER --name "Night Drive" --accent "#35E4E0"` makes a complete theme from one colour: `theme.json`
   with the 16 colour names that matter, a drawn background, a card, a preview and `pictures.txt` with every role and
   its size. Change the colours and put your own PNG files in place of the drawn ones.
   Or copy `sdk/examples/themes/contour/`. Its `draw.py` draws every picture with the Python standard library; change the
   accents or the shapes, or put your own PNG files in place of its output.
2. `nbte theme roles` prints the roles with their sizes. `nbte theme list REGISTRY.pbc` prints the colour names of a
   registry copied from your own head unit.
3. `nbte theme check THEME_FOLDER` reports every problem at once: an unknown role or colour, a wrong size, a missing
   alpha channel, a file that is too large or outside the folder.

More themes, with painted pictures, are in the Themes app: `apps/themes/looks/`.

### Background and cards

- `background.sky` is the background above the horizon, 1440x354 RGB. Its bottom row meets the top of
  `background.floor`.
- `background.floor` is the background below the horizon, 1440x186 RGB. The stock floor there stretches a strip of the
  picture, so the installer puts in a flat shape it makes itself together with the picture.
- `tile.card` is the skin of every home-screen card, 256x512 RGBA: the left half of a card, mirrored to the right. The
  title bar is rows 16-87, the body rows 95-464, the card's left edge is at x 67; what is outside may hold an ornament
  that reaches over the edge. Text and pictures are drawn over it. The Navigation card keeps its own look: it is a
  window for the map.
- `tile.glow` is the light at the bottom of the focused tile, 32x32 RGBA, stretched over the tile.
- `tile.arrow` is the arrow beside the focused tile, 64x64 RGBA. `button.arrow` and `button.arrow.pressed` are the large
  arrow at the edge of the large cards, 64x128 RGBA, pointing right; the screen mirrors it for the left side.
- `tile.reflection` and `tile.reflection.focus` are the reflections under the tiles, 256x64 and 256x128 RGBA;
  transparent pictures hide them.
- `line.horizon` is the bright line of the horizon, 512x2 RGB. `line.horizon.soft`, `line.horizon.light` and
  `background.glow` are the rest of the stock light there. Black (or transparent) pictures hide them.

### Lights that blink

`blink` in `theme.json` names a second frame of some pictures, by the same roles:

```json
"pictures": {"background.sky": "sky.png"},
"blink": {"background.sky": "sky-b.png"}
```

- The Themes app fades from one frame to the other and back, about 2 s for both, once the owner turns **Blinking
  lights** on. Without it the first frame stays, so it must look right alone. The lights rest while the knob turns.
- Both frames have the same size. Only the parts that differ are stored, at most 4 MB for a look: change the lights and
  leave the rest of the picture exactly as it is.
- The app finds a picture in the HMI by its size, so a role that shares its size with another one cannot blink;
  `nbte theme check` says so.
- `asset-tool theme` installs the first frame only.

In the monorepo `tools/theme_previews.py` shoots the preview of every theme from the emulator's home screen.

Use only pictures you drew or may redistribute. Stock BMW pictures do not belong in a theme.

## Install and undo

```bash
python3 asset-tool/nbtevo_assets.py theme sdk/examples/themes/contour --variant ice
python3 asset-tool/nbtevo_assets.py restore backups/<timestamp>
```

The theme is checked before anything is written. Each file is backed up, written, read back and compared by sha256, and
the partition is read-only again afterwards. Only files the head unit already has are replaced. The HMI reads colours
and pictures when it starts, so both commands show their result after a restart of the head unit. The Themes app on
the unit also changes the running menus.

A theme installed after another one starts from the stock files again: what the new theme does not name goes back to
stock. That needs the `backups/` folder of the earlier install on the same computer.

## Choose on the head unit

The Themes app (`apps/themes`) shows the looks on the iDrive screen with a preview, applies one and brings the stock
look back, all without a computer. It reads a flat form of the theme:

```bash
cd sdk && python3 -m nbte.theme flat THEME_FOLDER --out OUT
```

For other owners, pack it instead: `python3 -m nbte.theme pack THEME_FOLDER --out DIR` writes
`Theme_<name>.nbtpkg`, a package without a program that App Installer and the computer's installer put next to the
Themes app (0.3.0 or newer). The name has at most 19 characters and `version` is needed. A theme of a removed package
leaves the list; if it is in use, it stays until you choose another look.

Copy the files of `OUT` to `/var/opt/themes/packages/` on the head unit: a list for each variant, the previews, and all
other pictures together in one tar (Deck installs at most 128 files of an app). `preview` in `theme.json` names the
picture of the look (480x280); every variant may have its own. Use one of the two ways at a time: `restore` an install
made with `asset-tool` before you use the app, and choose **Stock look** in the app before you use `asset-tool`.

The themes that travel with the app are shown before an install too: on its page in the site's catalog and in its row of
the computer's installer. Both read the title, the sentence and the preview from the package, so a theme added in
`apps/themes/build.sh` appears there with the next build; one without a preview is left out.

## Apps follow the accent

`Highlighted_Active` is the accent. An app that draws its own screens reads it with `nbte/c/nbte_theme.h`:

```c
NbteColor accent = nbte_theme_accent(NBTE_RGB(255, 140, 20));   /* the app's own colour without a theme */
```

The header reads the registry of the head unit itself, so there is no second setting to keep in step, and `restore`
brings the apps back too. Deck, EngineMon and Telegram use it. Apps built from stock lists follow without any code.
