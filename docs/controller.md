# Controller keys in a plugin (T77)

Українською: [controller.uk.md](controller.uk.md).

Status: the GOT slots, the event class and the key codes were found in the emulator's ID6 `HmiMain3D`. The first
user is the Telegram app (stick tilts as arrows); the hook itself still has to be checked on a car.

## Where the keys come from

`HmiMain3D` takes every input event from `CHmiEventQueue::pop(bool)` and `CHmiEventQueue::pop(unsigned)`
(`_ZN14CHmiEventQueue3popEb`, `_ZN14CHmiEventQueue3popEj`, exported by `/opt/hmi/ID5/lib/libhmicom.so`). The
executable (ET_EXEC, loaded at `0x100000`, no RELRO) calls them through its PLT, so each has a GOT slot: an
`R_ARM_JUMP_SLOT` relocation in `DT_JMPREL`, in the writable data segment. `pop` returns a `CHmiEvent*` (0 when
there is none).

Controller input is a `CHmiControllerEvent`. It is recognised by its RTTI name, not by an address:
`vtable = *(void***)event`, `typeinfo = vtable[-1]`, name = `((const char**)typeinfo)[1]` = `"19CHmiControllerEvent"`.
The key code is the u32 at `event + 0x18`, the pressed flag the byte at `event + 0x1c`. Each key comes twice:
pressed 1, then 0.

| Code | Key | Code | Key |
|---|---|---|---|
| 1 | Menu | 9 | stick up |
| 2 | Back | 10 | stick down |
| 3 | Option | 11 | stick left |
| 8 | knob press | 12 | stick right |
| 13, 14 | turn (rotary) | | |

Stock behaviour on a plugin screen: up, down and right do nothing in a stock list; left leaves the screen (from a
child state it acts as Back).

## The SDK part: `sdk/nbte/c/nbte_controller.hpp`

- `controllerPatch(handler, log)` finds both GOT slots by walking the ELF in memory (header at `0x100000`,
  `PT_DYNAMIC`, `DT_JMPREL`/`DT_PLTRELSZ`/`DT_SYMTAB`/`DT_STRTAB`, symbol name). Nothing is hard-coded: when the
  magic, a table or a name does not match, nothing changes and it returns -1. Each slot gets a small stub that jumps
  to our wrapper; the wrapper calls the value the slot held before (libhmicom, the stub of another plugin, or a
  wrapper of the emulator's preload) and, for a `CHmiControllerEvent`, calls `handler(key, pressed)`. Events are only
  observed: never changed or swallowed.
- The write is one aligned word store. If the segment is not writable (or under `PT_GNU_RELRO`), the page is
  remapped from a RAM file as in `nbte_tilestate.hpp`. Returns 0 = patched, -1 = other firmware, -2 = write failed.
- Several plugins may hook the keys at once and be unloaded in any order. The stub lies on a page of its own that
  stays mapped when the plugin goes, so a plugin that hooked later can go on calling it.
- `controllerUnpatch()` (in the plugin's finalize) takes our wrapper out: a slot that still holds our stub gets its
  old value back, a stub under another plugin's passes every call on. Then it waits up to 0.2 s for calls in flight.
  Without it an unloaded plugin (`nbtdev --hot`) leaves the HMI calling freed code.
- `controllerReady()`: call `controllerPatch` only once it is true (the Telegram plugin checks it from its 1 s
  timer). On a car it is always true. In the emulator the controller preload turns the bench key panel on only when
  its own wrapper is called straight from the HMI; with our wrapper in between the panel would stay off and the HMI
  would ignore every turn of the knob. So there it waits until the first key has turned the panel on (hardware flag
  and enabled flag of the display service). The emulator is told by the HMI's GOT slot of pop: there it holds the
  preload's wrapper, not libhmicom's function.
- In the chat (child) state the HMI may also deliver the press as its own action: take it in one place only (the
  Telegram plugin ignores the action while the hook is in), or one press counts twice.
- The handler runs on the HMI thread that pops the event: keep it short (write to a pipe).
- `controllerPatch(handler, log, idle)` also calls `idle(queue)` on each thread before it waits for its next event. That
  is the way to run a short job on the HMI's own threads, for example on the one that draws: there
  `eglGetCurrentContext()` is not null. `controllerWake(queue)` wakes a waiting thread, `controllerWake()` all seen.
- Host test: `sdk/tests/test_controller.py` (fake ELF image, fake events, the wrapper).

## Known limits

- `controllerUnpatch` wakes every waiting `pop` and waits up to 0.2 s until all of them have left our code. A thread that
  takes longer would still return into freed code.
- Every load that hooked the keys leaves one 4 KB page behind.
