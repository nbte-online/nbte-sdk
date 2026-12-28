# Keep the processor free: background pace and redraws

[Українською](background-load.uk.md)

iDrive, the maps and the sound run on the same processor as your app. A daemon that looks around ten times a second
while nothing happens takes time from them. `nbte_power.h` slows a program down when it has no work and skips writing
or drawing what has not changed. The owner can change both, or switch them off, without a rebuild.

## In a daemon

```c
#include "nbte_power.h"

static struct nbte_power g_power;
static unsigned g_text_seen;

nbte_power_init(&g_power, "myapp", 120, 500, 5000);   /* working step, idle step, how long to stay awake, in ms */
while (!g_stop) {
    int busy = do_a_round();                          /* 1 = something is shown, or something came in */
    if (nbte_power_every(&g_power, &layout_ms, 1000))
        reload_layout();
    if (nbte_power_changed(&g_power, &g_text_seen, text, strlen(text)))
        write_whole(path, text);
    usleep(nbte_power_next(&g_power, busy) * 1000);
}
```

- `nbte_power_next` gives the wait before the next round. Call it once a round.
- `nbte_power_every` replaces "every N rounds", which stops being a time once the pace changes.
- `nbte_power_changed` compares with a checksum, so it needs no copy of the text or picture.
- Prefer one long wait that input ends early (`poll` on a socket) to many short sleeps.
- The idle step is also the longest delay of a press on the screen when the plugin talks to the daemon through a
  file. Keep it at 500 ms or less there.
- Walking through `/proc` opens a file for every process. Remember the process id you found and ask only that one.

A plugin runs inside the HMI. Give its timer two periods: a short one while the screen is open, a long one otherwise.

## The owner's file

`/var/opt/nbte/power.conf` holds the settings of all apps and survives updates. It does not exist until the owner
makes it; each app then uses its own values. A running app picks up a change within about 10 seconds.

| Key | Values | Meaning |
|---|---|---|
| `background` | `eco` (default), `full` | `full`: never slow down |
| `redraw` | `changed` (default), `always` | `always`: write and draw every round |
| `active_ms` | 10 to 10000 | step while there is work |
| `idle_ms` | 10 to 10000 | step while there is none; never shorter than `active_ms` |
| `settle_ms` | 0 to 600000 | how long to keep the working step after the last work |

A key with an app's name in front applies to that app alone and wins over the common one:

```
background=eco
hudtach.background=full
playnav.idle_ms=1000
```

Used by HudTach (`hudtach`), PlayNav (`playnav`), RCDash (`rcdash`) and Browser (`browser`).

## Measure

```
python3 devtools/cpulook/cpu_look.py --host 169.254.199.119 --seconds 60
```

It reads the processor time of our programs and the HMI twice and prints milliseconds per second (10 = 1 % of one
core). It only reads. In the emulator, idle on the home screen, one 60-second reading each:

| Program | Before | With `nbte_power.h` |
|---|---|---|
| HudTach | 3.7 | 0.6 |
| PlayNav | 4.9 | 1.9 |

The PlayNav figure includes a cheaper search for the CarPlay process. The emulator's processor is not the car's:
compare readings from one machine only.

## Source files

- [c/nbte_power.h](../nbte/c/nbte_power.h)
- [tests/test_power.py](../tests/test_power.py)

[SDK documentation by topic](README.md)
