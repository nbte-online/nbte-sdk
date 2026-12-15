# Controller touch pad in a plugin (T74)

Українською: [touchpad.uk.md](touchpad.uk.md).

Status: the patch installs in the emulator (its firmware holds the stock decoder in the slot). The emulator has no
touch pad, so no real status has been seen yet. The Browser's cursor was checked with synthetic `pad` lines only.

## Where the positions come from

Static reading of the ID6 `HmiMain3D` (addresses are runtime addresses of that build):

| What | Where |
|---|---|
| MOST function block CentralControlSystem, function AbsoluteCoordinates | proxy `CPxyCentralControlSystem::CccsAbsoluteCoordinates` |
| Proxy vtable, slot 6 = status decoder | vtable `0x3805ee8`, decoder `0x2115318` |
| Decoded fields in the proxy (opType `0x0C`) | `+0x78` lead (4 bits), `+0x7a` x1, `+0x7c` y1 (12 bits, 0..4095), `+0x7e` level1 (4 bits), `+0x80` state1 (0..3), `+0x84` x2, `+0x86` y2, `+0x88` level2, `+0x8c` state2 |

Stock users of these values: the handwriting and gesture code (`CTouchPadService`, `CTouchDataClient`) and the
CarPlay touch pad input. A plugin gets nothing, so the SDK hooks the decoder.

## The SDK part: `sdk/nbte/c/nbte_touchpad.hpp`

- `touchpadPatch(handler, log)` points slot 6 at our function. It calls the stock decoder first, so the HMI sees
  every status as before. When the decoder accepts a status, our function reads the fields back and calls the
  handler with `TouchpadStatus{lead, finger[2]{x, y, level, state}}`.
- The vtable page is copied to a RAM file and mapped over the original, as in `nbte_tilestate.hpp`. Nothing is
  written to disk; an HMI restart drops the patch. On other firmware (another value in the slot) nothing changes.
- `touchpadPatch(0, log)` puts the stock decoder back. A plugin calls it before it is unloaded.
- The handler runs on the HMI thread: keep it short.

## Open questions (a car is needed)

- Which `state` values mean "finger on the pad". The Browser assumes 1 and 2 (`touch_states` in `br_trackpad`).
- What `lead` and `level` carry (pressure, finger count?).
- How often statuses come while a finger moves. The Browser treats a jump over 1500 units as a lost lift.

The Browser logs its first 40 raw `pad` lines in `/dev/shmem/browser/browser.log`: one drive with a finger on the pad
answers all three.
