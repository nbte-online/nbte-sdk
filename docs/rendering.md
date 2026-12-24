# Drawing your own UI: the rendering routes and tools

[Українською](rendering.uk.md)

An app on NBT Evo can show its interface in several ways. They differ in how native it looks, how much the head
unit pays for it, what keeps working around it (popups, the controller, Back) and how far each is proven. This page
lists them side by side and says which to take. The research behind them is in the monorepo's
`docs/sdk-custom-ui.md` and `docs/sdk-custom-ui-routes.md`.

Status words: **car** = works on a car; **emulator** = checked only in the emulator; **car pending** = built and
checked in the emulator, the car check is still open.

## Pick a route

| You want | Take | Status |
|---|---|---|
| Settings, lists, menus, values | Native RHMI screen (A) | car |
| A small picture or gauge updated a few times a second | `image` component with a PNG (B) | car |
| A full-screen dashboard or your own UI that still behaves like an iDrive screen | App view (`nbte_appview`) | car pending |
| A square panel next to a list | Map screen panel (`mapHmiState`) | car pending |
| The whole screen, HMI hidden | Full overlay (`nbte_overlay_open`, route G) | car, with drawbacks |
| A web page | Stock browser by URL, or the Browser app | see below |

## The routes

### A. Native RHMI screen

The plugin's XML describes `hmiState`s with lists, labels, buttons, selects, checkboxes and images; the plugin fills
their models. The HMI draws everything in its own style.
See [hmi-states.md](hmi-states.md).

- **Pros:** looks and feels like a stock screen; the controller, Back, popups, speed locks and the 8.8"/10.25"
  layout all work by themselves. Costs nothing between updates. The most proven route.
- **Cons:** only the stock components and their properties. Model updates run on the HMI's thread: send them
  only when a value changed and at most a few times a second (EngineMon rebuilds its list at most twice a second).
- **Use for:** Apps, App Installer, settings, EngineMon's details list.

### B. `image` component with a PNG

The plugin draws into an `NbteCanvas` with `nbte_draw`, encodes a PNG (`nbte_png_encode`, deflate with a work buffer)
and sends it with `updateModel(id, Image)`.

- **Pros:** proven on the car (HeroSwap). No extra process, no LayerManager. The HMI's popups stay on top and the
  screen stays a native one.
- **Cons:** every frame goes through a Parcel and the HMI decodes the PNG on its own thread. A full-screen stored PNG is 1.5 MB:
  always give the encoder its work buffer. This route cannot animate; HMI CPU time in the emulator (idle 5 %, UiLab's
  Canvas lab, 2026-12-23):

  | Picture | 1 a second | 2 a second | 5 a second | 10 a second |
  |---|---|---|---|---|
  | 300x200, 25 KB | 9 % | - | 29 % | 52 % |
  | 1000x420, 52 KB | 23 % | 42 % | - | - |

  Stay at 5 a second for a small part and 1 a second for a large one. Never send faster than every 100 ms: at 50 ms
  the emulated unit stopped answering altogether.
- **Memory:** `nbte::showPng` hands the HMI a copy and frees its own. Before 2026-12-23 it left one PNG behind on
  every call; an app built with an older SDK has to be rebuilt.
- **Use for:** a picture, a chart or a slow gauge inside a native screen.

### App view: own window, HMI-managed (`nbte_appview`, NBT-218)

A separate program draws into its own QNX Screen window. On the car, `nbte_overlay` area mode puts that window over
the HMI below its title bar. The plugin's state is an ordinary `hmiState` with a list under the window. The plugin
writes one run file: shown, focus 0/1, gone. A popup or a notification takes the focus and the window hides with
one LayerManagerControl call; leaving the state ends the program.

```c
// plugin (C++)
static nbte::AppView view = {"/dev/shmem/myapp", "myapp-view", "MyApp"};
nbte::onScreen(app, kState, bmw::kHandlerShown, &onShown);   // view.shown(on)
nbte::onScreen(app, kState, bmw::kHandlerFocus, &onFocus);   // view.focus(on)
// program (C)
nbte_appview_open(&v, "/dev/shmem/myapp/view", NBTE_OVERLAY_SURFACE, NBTE_APPVIEW_TOP, argv[0]);
while (nbte_appview_poll(&v) >= 0) {
    if (changed) { draw(&v.screen.canvas); nbte_screen_present(&v.screen); }
    usleep(100000);
}
nbte_appview_close(&v);
```

- **Pros:** any look, full screen below the title bar, any frame rate the program can afford. Nothing of it runs on
  the HMI's thread: the plugin only writes a one-line file. The HMI keeps the title, the clock, the controller,
  Back and its popups, so the screen still behaves like an iDrive one. EngineMon's dashboard used 0.09 s of CPU in
  its first minute in the emulator.
- **Cons:** the car check of area mode is still open: render order, and whether the controller reaches the HMI
  while the window is shown. The window is the size of the HMI's layer, so 1440×476 on 10.25" and 1280×423 on 8.8":
  lay out from `canvas.w`/`canvas.h`, never from fixed numbers. The knob has to be read through the hidden list's
  `selectAction`. A turn back from row 0 is lost, so give the list one row per page or many blank rows (the
  Browser does).
- **Use for:** dashboards, full-screen apps. Users: EngineMon 0.3.0, Telegram 0.1.0-alpha.3 (sizes its layout from the
  HMI geometry, so the same build fits 8.8" units).

### Map screen panel (`mapHmiState`)

A `mapHmiState` gives the screen a 540×540 panel on the right (layer 0x600). A program draws it in its own window
with surface 0x202.

- **Pros:** the left half is a native list; the panel is the stock place for a picture, like the on-board computer.
- **Cons:** one fixed 540×540 square. It is the only native layer a plugin gets, and putting our surface into it is
  not yet checked on a car. In the emulator the panel is visible only through the sidecar wrapper.
- **Use for:** a list with a live picture next to it (EngineMon's details).

### G. Full overlay (`nbte_overlay_open`)

The window covers the whole screen and the HMI's surface 256 is hidden. A guard process gives the HMI back when the
app dies.

- **Pros:** the whole 1440×540, nothing of the HMI shows through. Proven on the car (the old Apps screen).
- **Cons:** the app owns everything the HMI did: the title, the clock, popups (a call or a park warning would be
  under it), Back and the controller. On the car the old Apps screen built this way felt laggy. Avoid it for new
  apps; take the app view instead.

### Web pages

- **Stock browser:** a `linkAction` of type open with a `URL` model opens BMW's own Internet browser. It works only
  when the car's browser device is available (the Online/Internet option). Content is blocked while driving. You
  cannot style it. Not in the emulator.
- **Browser app:** our engine `wkscreen` (QtWebKit) draws its own Screen window. Heavy, emulator only for now.
  Browser 0.2.0-alpha.6 (NBT-219) puts it on the app-view pattern without rebuilding the engine: the engine loads
  `nbte-screen-id.so` (`nbte_screen_id.c`) as its Screen library, which names the window as an ILM surface; the
  daemon puts that surface below the HMI's title in area mode and cuts the engine's own header off with
  `nbte_overlay_crop_top`. The same shim helps any program that makes its own Screen window.

## How the stock map is layered, and why our windows go over the HMI

LayerManager composes the screen from layers. The HMI draws into surface 256 on layer 0x80000000. Navigation draws
the map into its own surfaces on wal3d layers below it: 0x500 (map viewer) and 0x600 (native 0x80030000: the map
and the 540×540 preview panel, surfaces 0x601 map, 0x602 route guidance, 0x603 lane symbols). The HMI does not
paint the map. A layer widget in the state's layout (`CGfxWidgetLayer`, `nav_map_layer.pbw` or
`nav_previewmap_layer.pbw`) takes the layer, sets its destination rect, shows it and, after the first frame, draws a
mask asset that leaves that rect of the HMI's own frame at alpha 0. The map shows through that hole. The title bar,
popups and the controller stay the HMI's, because the HMI frame is still on top.

The widget only acts when its `LayerEnabled` property is 1, and only the navigation or browser activity code sets
it. A plugin cannot reach it, so a plugin cannot cut a full-screen hole. The one widget a plugin gets switched on
for it is the right panel of a `mapHmiState`: there the map activity itself takes 0x600, and our surface 0x202
(wal3d 0x602) draws in it. Everything larger goes the other way: our surface is put on the HMI's own layer after
256 (`nbte_overlay` area mode), below the top `top` HMI rows, and hidden with one call while a popup has the focus.
For the driver both look the same: the HMI's title bar on top, our picture below it. Area mode works without any
right we do not have.

What still needs the car: the render order of 0x602 against 0x601, and whether a window shown in area mode still
lets the controller reach the HMI. The emulator cannot answer either. It shows one window through the sidecar
wrapper and has no LayerManagerControl. The research log with OTF traces is in `docs/sdk-custom-ui.md` (T9,
NBT-216, NBT-218).

## Text

| Tool | What | Pros | Cons |
|---|---|---|---|
| `nbte_text` (`nbte_draw.h`) | built-in 5×7 bitmap font, integer scale | no files, tiny, exact pixels | blocky above scale 3, small character set |
| `nbte_ttf` (`nbte_ttf.h`) | TrueType outlines, antialiased, glyph cache | the unit's own UI look, any size, UTF-8 | needs the font file at run time, ~90 KB state + a cache (1 MB is plenty) |

Load the unit's font at run time from `/opt/hmi/ID5/data/ro/common/font/BMWTARG.ttf` (see `view_main.c` in
EngineMon or `examples/home`). Fall back to `nbte_text` when it cannot be read. Never put a BMW font into the
repository or a package.

## Rules for any drawing code

- Integer maths only: the unit's libc has no soft-float helpers. `nbte_draw` and `nbte_ttf` need none.
- Draw only when something changed; poll small files at 4–10 Hz rather than redrawing on a timer.
- Never draw on the HMI's thread. In a plugin only copy values and write files; drawing belongs to a program or to
  a rare `updateModel`.
- A program started by the plugin ends by itself when its run file is gone. Every wait has a timeout.
- Watch for QNX 6.5 traps: no unaligned word loads (`uint32_t *` casts on byte buffers), no `memalign` blocks freed,
  `rename()` and nested `mkdir` do not work in `/dev/shmem` (write a file with one `write()`).
- Size from the HMI's geometry (`nbte_overlay_hmi_geometry`, `nbte_appview_size`), never from 1440×540.

## In the emulator

The emulator has no LayerManager. Our windows show through a wrapper of the Screen library,
`<Plugins>/_emu/sidecar-wrap.so`: `nbte_screen` and `nbte_overlay` take it by themselves when the file is there (a car
never has it; `BDFS_SCREEN_LIB` names another library). Then `http://127.0.0.1:8780/api/hmi/frame` returns that window
(its size in `X-Frame-W`/`X-Frame-H`), not the HMI. Check the logic there (run file, focus, page, CPU) and leave
the layer composition to the car. Host tests draw to PNG: every app's `tests/` saves its frames.
