# Timer

[Українською](README.uk.md)

![Timer in the emulator](screenshot.png)

Run `bash build.sh` here to create `build/Timer-package`.
After installation, open My Vehicle > Apps > Timer.

Watch `Open for 0 s` count up once a second. Leave the screen to stop the timer.
Open it again to start from zero.

`nbte::onScreen` reports when the screen appears or disappears. Each call to `nbte::Timer::start`
schedules one tick. The callback calls `updateModel` and schedules the next tick.
When the screen disappears, `nbte::Timer::stop` cancels the pending tick.

[SDK guide](../../README.md)
