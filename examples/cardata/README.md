# CarData

[Українською](README.uk.md)

![CarData in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/CarData-package`. After installation, open My Vehicle > Apps > CarData.

The plugin subscribes to drive mode and GPS events at startup and unsubscribes at shutdown.
While the screen is visible, it refreshes the publishers and reads their RAM files immediately and every second.
It shows the numeric mode if the SDK has no name for it. The car sends the mode only when the driver turns the
switch, so it reads "--" until then. A dash pair (--) means the value is unavailable.
Without a GPS fix from the last two minutes, speed and heading stay blank (--) and GPS fix reads "no".

The SDK shares position data in RAM. The example never displays or logs coordinates or the city.
