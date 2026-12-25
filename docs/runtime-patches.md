# Run code on the HMI thread and patch tiles

[Українською](runtime-patches.uk.md)

`PluginApp::post` can update models on a framework thread. Creating a pad controller there can crash
`getHmiTimer`. Use the HMI thread for HMI objects.

1. Reserve a free `focusEvent` ID in XML with a target no state uses.
2. Install the dispatcher before triggering the event. It intercepts `CFocusEvent::perform` for this target
   and forwards other targets to the stock method. Only one plugin can own the hook per process.
3. Remove it before unloading. The hook checks the HmiMain3D build through `/proc/self/as` and refuses a mismatch.

From [nbte_hmithread.hpp](../nbte/c/nbte_hmithread.hpp), with `<focusEvent id="65" target="64101" />`
and the plugin's `onHmi` callback

```cpp
if (nbte::hmiThreadInstall(64101, &onHmi, log)) app->triggerEvent(65);
// During unload
nbte::hmiThreadRemove(log);
```

For all plugin pads, `nbte::tileStatePatch` redirects three pad manager calls in RAM. Selection stays in
ConnectedDrive. Restarting HMI discards the patch. Taps still use the original controller unless you install
`nbte::tileTapPatch` on a supported tile. Fall back with `nbte::tileTapStock`.
For one pad see [Home screen](home-screen.md).

`nbte::findObjects` scans writable heap mappings for vtable pointers. Scan once and check `objectAlive` before reuse.
A scan takes 1.1 to 1.5 seconds in the emulator, so never run it on the HMI thread. It copies the memory through
`/proc/self/as`: a heap page freed by another thread during the scan is skipped, where a direct read would crash
the whole HMI.

`nbte::scanMemory` is the same walk for your own search: `visit.see(words, address)` gets every chunk, `false` ends it.

## Typing into the text field on screen

[nbte_speller.hpp](../nbte/c/nbte_speller.hpp) gives letters from a keyboard or a phone to the speller of the HMI:

```cpp
nbte::spellerInstall(log);                  // once; false on other firmware
nbte::spellerType("BMW 330d");              // any thread: UTF-8, '\b' deletes one character, '\f' all, '\n' is OK
nbte::controllerWake();                     // the HMI thread sleeps in its event queue
void idle(void*) { nbte::spellerRun(); }    // on the HMI thread: the idle function of controllerPatch
nbte::spellerRemove(log);                   // in the plugin's unload
```

The letters go through the function the knob uses, so the plugin's `action` and `resultAction` arrive as usual. While
the car moves the HMI locks its fields, and a locked field takes nothing from here either. Do not log what was typed.
Checked in the emulator with an `<input>` of a plugin: Latin, Cyrillic, delete, OK. The fields of the telephone and
the navigation use the same class but need a phone or map data, so they and the dial pad are still to be tried in a car.

## Source files

- [c/nbte_hmithread.hpp](../nbte/c/nbte_hmithread.hpp)
- [c/nbte_firmware.hpp](../nbte/c/nbte_firmware.hpp)
- [c/nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp)
- [c/nbte_hmiscan.hpp](../nbte/c/nbte_hmiscan.hpp)
- [c/nbte_speller.hpp](../nbte/c/nbte_speller.hpp)

[SDK documentation by topic](README.md)
