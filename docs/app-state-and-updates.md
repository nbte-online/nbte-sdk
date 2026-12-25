# App state and updates

[Українською](app-state-and-updates.uk.md)

Rules for every app and for every release. They exist because we broke them: on 2026-12-16 an owner's car took an
update through the site, the old App Installer replaced NetLink's plugin folder, the internet settings that lived
there were gone, and the car could no longer reach the site to fix itself. The same thing had happened to the
internet settings before. A rule here is not optional; a review that finds a break of one blocks the release.

## 1. Where state lives

| What | Where | Survives |
|---|---|---|
| Code, pictures, texts, shipped defaults | plugin folder (`/net/hu-omap/fs/sda0/opt/hmi/ID5/data/ro/plugins/<App>/` on the car) | nothing: any installer version may replace the whole folder |
| Owner settings, on-screen switches, accounts, chosen network, files the app makes for the owner (backups, logs worth keeping) | `/var/opt/<app>/` | reboot, HMI restart, update, reinstall |
| Runtime only: screen text, pid, command pipe, current status | `/dev/shmem/<app>/` | nothing: RAM, gone at reboot |

- An owner choice is written to `/var/opt/<app>/` **at the moment it is made**. `/dev/shmem` may mirror it for a fast
  read by another process, never hold the only copy. "Tachometer off" in `/dev/shmem` came back on after a reboot.
- The plugin folder is read-only for the app at run time. Never write a `.conf` there.
- A package never ships a file at the path where the owner's choices are stored. Shipped defaults go in code or in
  `<app>.defaults.conf` in the plugin folder; the app reads defaults, then overlays `/var/opt/<app>/`.
- `/var/opt/<app>/` is `0700`; a file with a secret (password, token, key) is `0600`.

## 2. Writing and reading state

- Write to `name.tmp`, then `rename()` over `name`: a power cut never leaves half a file.
- Rewriting a config keeps keys the code does not know (a newer version may have written them). A slider save in
  HudTach dropped `show=` because it wrote only the keys it knew.
- A missing or broken file means defaults, never a crash or a blank screen.

## 3. Moving state

When a version moves state to a new place, its first start copies the old copy over if the new place is empty:

1. the old place in the plugin folder;
2. the newest `/var/opt/nbtdeck/backup/<App>.<stamp>/` (the App Installer's backup of the previous plugin folder:
   an old installer may already have thrown away the live copy);
3. defaults.

The old copy is left where it is. A test covers each source.

### Weather, Browser, Diag and Deck settings

The package ships only `<app>.defaults.conf`. Put overrides in the owner file. Keys you omit follow the
packaged defaults on each update.

| App | Owner file | Example keys |
|---|---|---|
| Weather | `/var/opt/weather/weather.conf` | `lat`, `lon`, `place`, `pad_cells` |
| Browser | `/var/opt/browser/browser.conf` | `engine_dir`, `url` |
| Diag | `/var/opt/diag/diag.conf` | `root` |
| Deck | `/var/opt/nbtdeck/deck.conf` | `cloud_host`, `addapps_view` |

On first start without an owner file, the app imports changed values and unknown keys from the old plugin
`.conf`. If there are no differences, it checks the newest copy containing that file under
`/var/opt/nbtdeck/backup/<App>.<stamp>/`. An empty owner file selects defaults and ends migration.
Deck reads Diag settings. Owner `root=` lines replace the entire default list.

## 4. Connection apps recover by themselves

An app that brings internet or talks to the site (NetLink, App Installer):

- brings the saved path up again at every start, without the owner opening its screen;
- notices a lost link (no route, no answer, device gone) and retries with a growing pause, forever, without the screen;
- shows on its screen what it is doing and the last error in words, never only "No".

## 5. Every wait has an end

- Every network wait, transfer and child process has a timeout.
- A transfer that stops either continues from where it stopped when the link comes back, or ends cleanly: partial
  files deleted, nothing installed, a message on the screen and on the site. A transfer that hangs at 41 % with no
  way out is a bug.
- Every long action on the car's screen has Cancel.

## 6. Install order

- One Approve on the car covers a whole batch.
- The App Installer updates itself **last** in a batch.
- A car whose App Installer is older than 1.6.0 (it cannot keep files an app made) gets the App Installer alone
  first; the rest follows only after the car reconnects with the new version.
- A failed app stops the batch; the site shows what was installed and what was not.

### An app that changed files outside its folder

It takes the change back when it is removed: `before_remove=<program> [word]` in `nbtapp.ini` names a program of the
app's folder, for example `before_remove=themes-qnx restore`. The App Installer (1.6.46 and newer) and the SSH installer
run it before they remove the app and wait up to 180 seconds. It exits with 0 only when everything is back to stock;
with any other code the app stays installed, so that the owner still has the tool that can repair the unit.

## 7. Releases

- The site serves only released versions: `lab/nbt_release.py check --deploy` fails on anything else, and the
  deploy runs it.
- Before a release, the **upgrade test** passes: previous released set installed, owner settings written (every
  setting the app has), update through the site path, reboot, then the settings, the internet path and the online
  state are as before. A fresh install in the emulator does not count: its plugin folders are refilled at boot.
- A report on a release says what was checked on the car, what only in the emulator, and what not at all.

## Review checklist

- [ ] No owner setting or switch written only to the plugin folder or `/dev/shmem`.
- [ ] Shipped files do not overwrite owner choices.
- [ ] Config writes are atomic and keep unknown keys.
- [ ] State moved from an old place has a migration with a test, including the installer backup.
- [ ] Every wait has a timeout; every long action has Cancel or a clean failure.
- [ ] The upgrade test passed for this release.
