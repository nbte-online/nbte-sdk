# Test on the host and in the emulator

[Українською](emulator-and-tools.uk.md)

1. Run `nbte lint` for workspace style and `nbte test` for host suites. Check plugin imports before deployment.
2. With the emulator running, `nbte dev Weather` checks XML, builds, hot deploys, reviews screens and runs app tests.
3. For colours, inspect the actual values with `nbte theme list REGISTRY.pbc`. Names can be misleading.
   Write a copy with `nbte theme apply REGISTRY.pbc THEME.json --out OUT.pbc`.

`python3 -m nbte.check_symbols [PLUGIN…]` checks that every symbol a plugin imports exists in the firmware libraries.

- `header_probe.cpp` — A probe plugin that touches every declaration of the header; `python3 -m nbte.check_symbols`
  builds it.
- `nbte.labels` — `python3 -m nbte.labels apps/*/res/*.xml`; `width`, `fits`, `clipped`, `hidden_rows`,
  `repeated_ids` — Host check of an app's screen XML (no emulator, instant): label texts the screen would cut (658
  px of room in the 40 px HMI font, glyph widths measured once from the firmware font into a local
  `work/fonts/label-advances.json`, not shipped), rows below the 6th that cannot be scrolled to (a label takes no
  focus; one more row is visible after the last button), and component ids used twice (the HMI crashes when the
  plugin unloads). `nbte dev` runs it as its first step

## Emulator developer tools: `nbte.emu`

For [nbte-emulator](https://github.com/nbte-online/nbte-emulator) only (the head unit + the 6WB cluster in QEMU);
never used on a car. Read-only: breakpoints, reading registers and memory,
single-step. We never write registers or call functions in the guest. The module refuses to trace address 0x804BD1F4.

- `nbte.emu.runs` — `python3 -m nbte.emu.runs` — Live run directories of the head unit and the 6WB, URLs of
  kombi-sim and idrive-web
- `nbte.emu.frames` — `cluster|hud|hmi|nav [OUT.png]`, `6wb cluster|hud [OUT.png]` — A display frame from idrive-web
  as PNG (`nav` = centre of the cluster); `6wb` takes it straight from the 6WB's QEMU. Cluster and HUD are what the
  real 6WB firmware draws, so HUD apps are checked as on the car (kombi-sim's `/hud` page is only a drawing)
- `nbte.emu.guest` — `enable`, `run CMD`, `upload LOCAL REMOTE` — Head-unit shell: inetd through the serial shell +
  hostfwd 2222, then ssh
- `nbte.emu.gdb` — `break TIMEOUT ADDR...`, `trace SECONDS ADDR...` — Read-only gdbstub of the live 6WB through QMP
- `nbte.emu.qmp` — (library) — One QMP or human monitor command to a running QEMU; every tool uses it
- `nbte.emu.gss` — `dis`, `sym`, `addr`, `xref`, `dref`, `str` — Static analysis of the 6WB firmware (symbols from
  the image itself, llvm-mc)
- `nbte.emu.sixwb` — `hudgate`, `read ADDR N` — RAM of the live 6WB (vehicle.ram): inputs of the navigation HUD gate
- `nbte.emu.tiles` — library (`review`, `show`, `bring`) — Review of main-menu tiles: state into the guest → tile
  PNG / sheet / comparison with a reference; `bring` finds the tile and selects the pad itself
- `nbte.emu.screens` — library (`review`, `text_review`, `menu_review`) — Review of an app's own screens (an app
  without idle polling goes through the menu, `menu_review`): state into the guest → the app opens the screen from a
  request file (`nbte/c/nbte_dev.hpp`) → PNG sheet / comparison with a reference
- `nbte.emu.menu` — `python3 -m nbte.emu.menu KEY ENTRY... [--out FILE.png]`, class `Walker` — Walks the HMI menu by
  position without races: the list is scrolled to the top, every step waits for the screen to change; a screenshot
  at the end
- `nbte_dev.hpp` — Hooks for reviewing screens from the host (emulator only).

Run from the `sdk` directory (or after `pip install .`, or with `PYTHONPATH=<path to sdk>`). Paths can be overridden
with environment variables: `IDRIVE_RUNS`, `NBTE_BIMMULATOR`, `NBTE_IDRIVE_WEB`, `IDRIVE_SERIAL0_SOCKET`,
`NBTE_GSS_IMAGE`, `NBTE_LLVM_MC`, `NBTE_GUEST_SSH_PORT`.

The full cycle of a hint in the emulator, from the head unit to the cluster:

```bash
python3 -m nbte.emu.guest enable
python3 -m nbte.emu.guest upload native/hudsend/build/hudsend /dev/shmem/hudsend   # built by native/hudsend/build.sh
python3 -m nbte.emu.guest run "/dev/shmem/$(python3 -m nbte.nav hudsend right 150 m both)"
python3 -m nbte.emu.frames nav nav.png
```

## Who uses it

- Every app repository: the C side through `vendor/nbte/c`, host tests through `vendor/nbte`.
- [nbte-installer](https://github.com/nbte-online/nbte-installer): installation logic and the package format.
- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) and
  [nbte-emulator](https://github.com/nbte-online/nbte-emulator): `nbte.emu`, `nbte.tilesim`, `nbte.pad`.
  The emulator's cluster transports (MOST ring, kombi-sim HTTP) are built on `nbte.nav`; the path to the SDK is set
  with `NBTE_FRAMEWORK`.

## Source files

- [c/header_probe.cpp](../nbte/c/header_probe.cpp)

- [cli.py](../nbte/cli.py)
- [lint.py](../nbte/lint.py)
- [labels.py](../nbte/labels.py)
- [theme.py](../nbte/theme.py)
- [check_symbols.py](../nbte/check_symbols.py)
- [emu/guest.py](../nbte/emu/guest.py)
- [emu/frames.py](../nbte/emu/frames.py)
- [emu/menu.py](../nbte/emu/menu.py)
- [emu/screens.py](../nbte/emu/screens.py)
- [emu/tiles.py](../nbte/emu/tiles.py)
- [c/nbte_dev.hpp](../nbte/c/nbte_dev.hpp)

[SDK documentation by topic](README.md)
