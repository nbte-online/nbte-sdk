# Coding standard

[Українською](coding-standard.uk.md)

One way to name and lay out code in the SDK and in every app built on it. The rules write down what most of the
code already does, and they follow the conventions of the BMW HMI where our code meets it. `nbte lint` checks the
parts a machine can check; a review checks the rest.

## Why

The apps are read by people who did not write them: other owners, other agents, you in half a year. Code that
looks the same everywhere is read faster, and a name that says what it is needs no comment. On the BMW side the
HMI is C++ with its own style; a plugin that talks to it in the same style is easier to compare with the firmware.

## Rules for every language

1. **A file opens with a comment** that says what it is and how to call or build it. Python: a module docstring.
2. **A function fits in 60 lines.** Longer means it does more than one thing: split it.
3. **A line fits in 120 characters.** Exceptions: generated tables (glyphs, fonts), translations and URLs.
4. **English** in code, comments and identifiers. Ukrainian is for docs (`name.uk.md`) and translated UI texts.
5. **A name says what the thing is.** No single letters outside short loops and math (`i`, `x`, `y`). Common
   abbreviations are fine: `hmi`, `hud`, `gps`, `cds`, `api`, `xml`, `http`, `url`, `id`, and a module prefix that
   its header explains (`pn_` for PlayNav, `nl_` for NetLink).
6. **No magic numbers in logic.** An HMI state id, event id or model id used in code gets one named constant, next
   to the XML that defines it.
7. **A comment explains why**, not what the next line does. No commented-out code; git keeps old versions.
8. **No path of one machine** (`/Users/...`, `/home/...`) in sources.
9. **External names stay as they are.** BMW ABI symbols, POSIX and QNX types, `extern "C"` entry points, protocol
   fields and framework methods (`setUp`, `do_GET`) keep their names even when they break the rules below.

## Names by language

| Language | Functions | Types | Variables and fields | Constants | Globals | Files |
|---|---|---|---|---|---|---|
| C | `snake_case`, public ones with the module prefix | `struct snake_case`, `typedef PascalCase` | `snake_case` | `UPPER_SNAKE_CASE` | `g_snake_case` | `snake_case.c` |
| C++ | `lowerCamelCase` | `PascalCase` | `lowerCamelCase` | `kPascalCase` | `g_lowerCamelCase` | `snake_case.cpp` |
| Python | `snake_case` (PEP 8) | `PascalCase` | `snake_case`, private `_name` | `UPPER_SNAKE_CASE` | module-level `UPPER_SNAKE_CASE` | `snake_case.py` |
| JavaScript | `lowerCamelCase` | `PascalCase` | `lowerCamelCase` | `UPPER_SNAKE_CASE` | — | `lowercase.js` |
| Shell | `snake_case` | — | local `snake_case`, exported `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` | — | `kebab-case.sh` |

Macros are `UPPER_SNAKE_CASE` in every C-family language. Namespaces in C++ are lowercase: `nbte`, `bmw`.

## The BMW layer (C++)

Code that declares or implements HMI interfaces follows the firmware:

| What | Style | Example |
|---|---|---|
| Namespace | `bmw::`, our own code `nbte::` | `bmw::IPluginApp` |
| Interface | `I` + PascalCase | `IPluginApp` |
| Class that implements an interface | `C` + PascalCase | `CPluginApp` |
| Member of such a class | `m_` + lowerCamelCase | `m_screenId` |
| Method | lowerCamelCase | `onEvent`, `setText` |

A plain struct that only carries data (a DTO, a row of a table) keeps fields without a prefix. Do not rename
symbols of `nbte/c/bmw_pluginapp.hpp`: they must match the firmware exactly.

## App resources

| File | Rule |
|---|---|
| `res/<App>.xml` | PascalCase file name; ids are decimal numbers; tags spelled as the HMI spells them (`hmiState`, `raAction`, `raImageModel`); a state's visible title goes in `text` |
| `res/nbtapp.ini` | fixed name; keys `snake_case`; translations as `key_uk`, `key_ru` |
| Pictures | `snake_case.png`; no stock BMW art, fonts or firmware files in the repository |

## Checking

```bash
nbte lint                    # whole workspace: new problems fail, known ones are in the baseline
nbte lint apps/weather       # one folder
nbte lint --all              # known problems too
nbte lint --baseline         # rewrite the baseline after fixing old problems
python3 tools/test.py lint   # the same check as the first line, part of every full test run
```

`nbte lint` checks file headers, line and function length, single-letter globals and Python names. Problems that
existed when the standard was written are kept in `lint-baseline.txt` at the workspace root: they do not fail the
check, but code you touch should leave the baseline shorter, never longer. The SDK itself is checked more strictly by
`tests/test_style.py`, which has no baseline.
