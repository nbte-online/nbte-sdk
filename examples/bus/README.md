# Bus

[Українською](README.uk.md)

![Bus in the emulator](screenshot.png)

Run `bash sdk/examples/bus/build.sh` from the workspace root. Install the entire
`sdk/examples/bus/build/Bus-package` folder in the emulator. Open **My Vehicle > Apps > Bus**.
The plugin checks for a listener on `127.0.0.1:43851` and starts the adjacent `busd` if needed.

* Press **Call add(2, 3)** to see **Reply: 5**. Each call uses a new connection and a 30 ms timeout
  per receive. If the daemon is still starting, press again.
* Watch **Daemon counter**. Once a second the daemon publishes elapsed seconds with
  `nbus_provide("bus-example", ...)` to `/dev/shmem/nbte/bus-example`. The plugin reads the frame with
  `nbus_state_read`. Leaving the screen stops the timer. Reopen it to see the daemon kept counting.

The example accepts the compact requests produced by `nbte.bus.pack_request` (up to 255 bytes).
`ping` takes an empty object and returns `"pong"`. `add` takes two integers named `a` and `b`, each
between −1,000,000,000 and 1,000,000,000. For example, `{"m":"add","a":{"a":2,"b":3}}` yields
`{"ok":true,"r":5}`. Each JSON body follows a four-byte big-endian length.

Run `python3 tools/test.py SDK` for the host test. It uses a temporary folder and a private loopback port.
