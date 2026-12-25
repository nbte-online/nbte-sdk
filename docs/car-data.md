# Read vehicle data and exchange messages over nbus

[Українською](car-data.uk.md)

One plugin listens to the Car Data Service. Read its latest RAM values with `nbte_gps_read()` and
`nbte_drive_read()`. Check `fix` before using coordinates. Mode -1 means no data yet. Mode names assume
cluster numbering, still unverified on a car. Never log or send full precision coordinates.

Weather rounds to two decimal places in `apps/weather/src/weatherd.c` after a successful read.

```c
*lat = nbte_gps_round(car.lat_e6, 2);
*lon = nbte_gps_round(car.lon_e6, 2);
```

- `nbte_gps.h`, `nbte_gps_cds.hpp` — The car's GPS position in RAM (`/dev/shmem/nbte/gps`): one plugin publishes,
  any app reads (with the map's town).
- `nbte_drive.h`, `nbte_drive_cds.hpp` — The driving mode (COMFORT / SPORT / ECO PRO) in RAM
  (`/dev/shmem/nbte/drive`), same pattern.
- `nbte_vehicle.h`, `nbte_vehicle_cds.hpp` — Fuel, range and mileage in RAM (`/dev/shmem/nbte/vehicle`), same pattern.
  The mileage (`driving.odometer`) is not yet checked on a car: the emulator never sends it.
- **Vehicle data** — 6WB PDU slots (clock, odometer, temperature, gear), 236 incoming cluster messages, GPS position
  from the head unit, OBD through the gateway (read-only) — [rcbridge](https://github.com/nbte-online/nbte-rcbridge)
  (OBD through the gateway), [rcdash](https://github.com/nbte-online/nbte-rcdash) (RaceChrono data on a tile),
  [weather](https://github.com/nbte-online/nbte-weather) (GPS position of the head unit)
- **Internet** — en5 (ASIX USB Ethernet), BT PAN from a phone (PANU), network check in NetLink —
  [netlink](https://github.com/nbte-online/nbte-netlink)
- `nbte.bus` — **nbus**, the single contract our modules use to talk to each other. Framing is pure logic; sockets
  and files are a thin I/O layer

The SDK does not specify a separate RCBridge payload. The following contract covers nbus.

## nbus: communication between modules

`nbte.bus` (Python) + `nbte/c/nbte_bus.hpp` (C/C++) share one wire frame: 4 bytes of big-endian length, then JSON
`{"m":method,"a":args}` (request) / `{"ok":true,"r":...}` or `{"ok":false,"e":...}` (response). Two patterns:

- **call** (request/response): a short-lived TCP connection to `127.0.0.1:<port>`, one request → one response.
  `bus.call(port, method, args)` ↔ `bus.serve(handlers)`; in C, `nbus_call(...)`. For commands between processes.
- **state** (publish/subscribe of the last value): the producer atomically rewrites a file with one frame (one
  `write()` + `ftruncate`, **no** `rename()`, because `/dev/shmem` on QNX 6.5 does not have it); consumers read the
  current value. `bus.publish_state`/`read_state` ↔ `nbus_state_write`/`nbus_state_read`. For the latest status.

```bash
python3 -m unittest discover -s tests            # includes the bus tests (framing, loopback call, state, capabilities)
python3 -m unittest tests.test_nbus_interop      # C client <-> Python server, the same wire format
python3 -m nbte.bus echo-serve 50055 &           # manual check: a ping/echo endpoint
python3 -m nbte.bus call 50055 echo '{"x":1}'
```

### Capabilities: dependencies between modules

Each app states who needs whom in `res/nbtapp.ini` (`provides=` / `requires=` / `optional=`, comma-separated
capability names). The installer uses these fields to install dependencies and to warn
before removal. nbus gives the same at run time, with one rule: **the capability name is its nbus address**.

- A provider publishes the state file `/dev/shmem/nbte/<capability>` every cycle: `bus.provide(cap, args)` ↔
  `nbus_provide(cap, json)`. The `"ts"` field is added automatically.
- A consumer reads it: `bus.use(cap)` ↔ `nbus_use(cap, ...)`. On `None` / a negative code (no provider, nothing
  published yet, or the value is older than 120 s) it **degrades**: works without it or does the job itself. That is
  how an optional dependency works without crashes.
- `NBTE_CAPS` overrides the directory (tests, emulator). Manual check: `python3 -m nbte.bus use internet`.

The live example is `internet`. Not every app needs it, but one that declares `requires=internet` or
`optional=internet` gets access: NetLink (`provides=internet`) finds the io-pkt stack that currently has internet and
publishes `{"online","stack","dns","local_ip","public_ip","ts"}`. Weather takes that stack through
`nbus_internet_stack()` (stack `default` → no `SOCK`). Without NetLink, Weather does not go online and shows
"No internet (NetLink)". For `requires=internet` the installer installs NetLink as a dependency and separately shows
"needed on site: internet in the head unit".

## Source files

- [c/nbte_gps.h](../nbte/c/nbte_gps.h)
- [c/nbte_gps_cds.hpp](../nbte/c/nbte_gps_cds.hpp)
- [c/nbte_drive.h](../nbte/c/nbte_drive.h)
- [c/nbte_drive_cds.hpp](../nbte/c/nbte_drive_cds.hpp)
- [c/nbte_vehicle.h](../nbte/c/nbte_vehicle.h)
- [c/nbte_vehicle_cds.hpp](../nbte/c/nbte_vehicle_cds.hpp)
- [bus.py](../nbte/bus.py)
- [c/nbte_bus.hpp](../nbte/c/nbte_bus.hpp)

[SDK documentation by topic](README.md)
