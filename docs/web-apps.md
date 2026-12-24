# Web apps: a page, a script and car data

[Українською](web-apps.uk.md)

A web app is a folder with HTML, JavaScript and CSS. The Browser app shows it full screen and answers its questions
about the car. There is no compiler, no HMI plug-in and no restart of the head unit after an install. Use it for
gauges, lists and forms; for a home-screen tile or an own row in a stock list write a [plugin](app-and-plugin.md).

![The Tachometer example with test values](../examples/tachometer/screenshot.png)

Checked in the emulator on 2026-12-24, not yet on a car. The car must have Apps, App Installer and Browser with its
engine; every web app shares that one engine.

## Start

```sh
nbte web new MyDial            # a folder with a working app
nbte web serve MyDial          # http://127.0.0.1:8420/MyDial/ in this computer's browser, made-up car data
nbte web check MyDial          # what the head unit cannot take
nbte web pack MyDial --out .   # MyDial.nbtpkg for a release
```

Without the SDK: `nbte web bundle --out nbteweb.pyz` makes one file that needs only Python 3, with the same commands
(`python3 nbteweb.pyz new MyDial`).

In the emulator: `devtools/nbtdev/nbt_dev.py deploy MyDial --from MyDial --hot`, then **Apps → MyDial**.

## The folder

| File | What it is |
|---|---|
| `nbtapp.ini` | `title=`, `summary=`, `web=index.html`, `apps_list=yes`, `requires=browser` |
| `version.txt` | the version, for example `0.1.0` |
| `index.html` and the rest | `.html .js .css .json .svg .png .jpg .gif .ttf .woff`, all beside each other: a package has no subfolders |

The folder's name is the app's name. Keep the whole app under 4 MB and bring every file along: the car may have no
internet.

## nbte.js

The page loads `/nbte/nbte.js`; the head unit serves it.

```js
var stop = nbte.car.watch(function (car) {      // about four times a second
    if (!car) return;                           // the head unit did not answer
    dial.textContent = car.rpm === null ? '--' : car.rpm;
});
nbte.notify('Oil is warm');                     // a pop-up with a button that opens this app
nbte.cluster.show('Trip', ['87 km/h', 'D3']);   // a list on the instrument cluster or the HUD
nbte.cluster.hide();
```

| Field of `car` | Value |
|---|---|
| `rpm`, `speed` | engine speed, road speed in km/h |
| `gear` | `P`, `R`, `N`, `D`, or `D1`...`D8` in the manual mode |
| `fuel`, `range` | tank level and range as the car sends them |
| `mode` | driving mode, or `null` |
| `gps` | position rounded to 0.01 degree (about 1 km), or `null` |
| `cds` | the raw answers by property name |

A value the car has not sent is `null`. `notify` takes Latin letters only, at most 60 characters. The cluster list has
a title and up to three rows; about 25 characters of each fit. It disappears when the app leaves the screen.

## Screen and controller

The page gets the display without a header of 56 pixels and a toolbar of 64: 1440x420 on the 10.25" screen, 1280x360 on
the 8.8" one. Lay it out with flex and percentages. Turning the controller moves the focus through links, buttons and
fields and then the toolbar; pressing works the focused one. So use real `<button>` and `<a href>` elements and give
`:focus` a visible style. Keep the first focused element first on the page: right after opening, a turn to the left
does nothing. The page is drawn at most about seven times a second: no smooth animation.

## What the engine can do

WebKit of 2016, measured in the emulator with engine `wkscreen-3e81b74f`:

| | Works | Does not work |
|---|---|---|
| Syntax | `let`, arrow functions, classes, template strings, destructuring, default values, `for...of`, generators, spread in calls | modules, `async`/`await`, `?.`, `??`, `**`, spread in objects, `catch` without `(error)`, class fields, a comma after the last parameter, `1_000`, regular expressions with the `s` flag or lookbehind |
| Functions | `Promise`, `Map`, `Set`, `Symbol`, `Reflect`, `XMLHttpRequest`, `WebSocket`, `Worker`, `localStorage`, `Intl`, `MutationObserver`, `requestAnimationFrame`, `URL` | `fetch`, `Proxy`, `Object.entries`, `padStart`, `NodeList.forEach`, `URLSearchParams`, `IntersectionObserver`, `ResizeObserver`, WebGL |
| CSS | flex, variables, `calc()`, `vh`, `object-fit` | grid, `gap`, `position: sticky`, `clamp()`, `inset` |

New syntax stops the whole file, so `check` and `pack` refuse it. Missing functions and CSS are hints: a replacement of
your own may cover them. `check` reads text, it does not parse the language; class fields and regular expressions are
not looked at. Vue 3 needs `Proxy` and does not run; Vue 2 and Preact do not need it.

## What is shared and what is closed

- All web apps have one address, `http://127.0.0.1:8420`, so they share `localStorage`: begin the keys with your app's
  name, and keep no secrets there.
- The server listens on the head unit only. Requests under `/nbte/` need the header that `nbte.js` sends, so a website
  open in the browser cannot read the car.
- `nbtapp.ini` and unknown file types are not served.
- The app cannot write files on the head unit or send anything to the car's buses.

The server is `apps/browser/src/br_web.c`, its actions are in `br_actions.c`.
