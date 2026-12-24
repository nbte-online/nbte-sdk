# Show navigation and media on the HUD and cluster

[Українською](hud-and-cluster.uk.md)

The modules for the car are pure logic with no I/O. They work both on a PC and inside the installer.

Choose a target, generate the command on the host and use the native sender on the head unit.
Example from [nbte/nav.py](../nbte/nav.py). `both` selects the 6WB cluster and HUD. Select `6wa` separately.

On the head unit the message is sent by [hudsend](../native/hudsend). It is a DSI client of `DSYSMOSTServer`; it
waits for the ResultAck itself and returns exit code 0 / 1 / 2 / 3.

```bash
python3 -m nbte.nav hudsend right 150 m both
python3 -m nbte.nav hudsend-hide 6wa
```

The first command prints a line starting with `hudsend 0:220:0020`.
The second prints `hudsend 0:204:000100`.

- **Cluster and HUD** — Own navigation hints (arrow + distance) on the 6WB cluster, the 6WB HUD and the 6WA; the
  cluster firmware draws them itself through MOST HUDTerminal — `nbte.hudterm`, `nbte.nav`,
  [hudsend](../native/hudsend), [playnav](https://github.com/nbte-online/nbte-playnav)
- `nbte.iap2` — iAP2 route guidance (CarPlay): turns the phone's stream into hints for `nbte.nav`; a synthetic drive
  for tests; its C twin is in [playnav](https://github.com/nbte-online/nbte-playnav), tables for it come from
  `python3 -m nbte.nav c-header`
- `nbte.hudterm` — The HUDTerminal protocol (FBlock 0x82): instances, operation and function codes, the argument
  format of [hudsend](../native/hudsend) (`INST:FKT[:OP]:HEX`)
- `nbte.kilist` — A list on the 6WB cluster inside the rev counter (MOST FBlock 0xCA KIList): `window` (3 rows +
  cursor), `title` (two lines of text), `off`; verified in the emulator; the C side is
  [nbte_kilist.h](../nbte/c/nbte_kilist.h), example [clusterlist](../examples/clusterlist/README.md);
  [playnav](https://github.com/nbte-online/nbte-playnav) shows its media list there
- `nbte.nav` — Navigation hints: arrows, profiles 6WB / 6WB-HUD / 6WA, show/hide sequences. CLI: `dump`, `hudsend`,
  `hudsend-hide`

## Source files

- [nav.py](../nbte/nav.py)
- [hudterm.py](../nbte/hudterm.py)
- [iap2.py](../nbte/iap2.py)
- [kilist.py](../nbte/kilist.py)
- [nbte_kilist.h](../nbte/c/nbte_kilist.h)
- [nbte_hudsend.hpp](../nbte/c/nbte_hudsend.hpp): run hudsend from an HMI plugin

[SDK documentation by topic](README.md)
