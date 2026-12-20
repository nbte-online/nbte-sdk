# Перевірки на комп’ютері та в емуляторі

[English](emulator-and-tools.md)

1. Перевірте стиль робочого простору через `nbte lint`, запустіть локальні тести через `nbte test`.
   Перед розгортанням перевірте імпорти плагіна.
2. У запущеному емуляторі `nbte dev Weather` перевіряє XML, збирає й оновлює застосунок без перезапуску,
   перевіряє екрани й запускає тести застосунку.
3. Перегляньте фактичні кольори через `nbte theme list REGISTRY.pbc`. Назви можуть вводити в оману.
   Запишіть копію через `nbte theme apply REGISTRY.pbc THEME.json --out OUT.pbc`.

`python3 -m nbte.check_symbols [PLUGIN…]` перевіряє, що кожен символ, який імпортує плагін, є в бібліотеках прошивки.

- `header_probe.cpp` — Плагін-проба, що торкається кожного оголошення заголовка; його збирає
  `python3 -m nbte.check_symbols`.
- `nbte.labels` — `python3 -m nbte.labels apps/*/res/*.xml`; `width`, `fits`, `clipped`, `hidden_rows`,
  `repeated_ids` — Перевірка XML екранів апки на хості (без емулятора, мить): тексти label, що їх обріже екран
  (місце 658 px шрифтом HMI 40 px, ширини символів один раз виміряні зі шрифту прошивки в локальний
  `work/fonts/label-advances.json`, не поширюється), рядки нижче 6-го, до яких не докрутити (label не бере фокус;
  після останньої кнопки видно ще один рядок), і id компонентів, ужиті двічі (HMI падає на вивантаженні плагіна).
  `nbte dev` запускає її першим кроком

## Dev-інструменти емулятора: `nbte.emu`

Тільки для [nbte-emulator](https://github.com/nbte-online/nbte-emulator) (головний блок + приборка 6WB у QEMU), до
авто не застосовуються. Тут лише читання: брейкпоінти, читання
регістрів і пам'яті, single-step. Запис регістрів або виклик функцій у госте не робимо ніколи.
Адресу 0x804BD1F4 модуль відмовляється трасувати.

- `nbte.emu.runs` — `python3 -m nbte.emu.runs` — Живі run-теки HU і 6WB, URL kombi-sim та idrive-web
- `nbte.emu.frames` — `cluster|hud|hmi|nav [OUT.png]` — Кадр дисплея з idrive-web у PNG (`nav` = центр приборки) —
  `6wb cluster|hud [OUT.png]` бере кадр прямо з QEMU 6WB. Панель і HUD малює справжня прошивка 6WB, тому застосунки
  HUD можна перевіряти як на авто. Сторінка `/hud` у kombi-sim є лише ілюстрацією.
- `nbte.emu.guest` — `enable`, `run CMD`, `upload LOCAL REMOTE` — Shell блоку: inetd через serial-shell + hostfwd
  2222, далі ssh
- `nbte.emu.gdb` — `break TIMEOUT ADDR...`, `trace SECONDS ADDR...` — Read-only gdbstub живого 6WB через QMP
- `nbte.emu.qmp` — (бібліотека) — Одна команда QMP або монітора до запущеного QEMU; нею користуються всі інструменти
- `nbte.emu.gss` — `dis`, `sym`, `addr`, `xref`, `dref`, `str` — Статичний аналіз прошивки 6WB (символи з самого
  образу, llvm-mc)
- `nbte.emu.sixwb` — `hudgate`, `read ADDR N` — RAM живого 6WB (vehicle.ram): входи HUD-гейта навігації
- `nbte.emu.tiles` — бібліотека (`review`, `show`, `bring`) — Огляд плиток головного меню: стан у гостя → PNG плитки
  / аркуш / порівняння з еталоном; `bring` сам знаходить плитку і вибирає pad
- `nbte.emu.screens` — бібліотека (`review`, `text_review`, `menu_review`) — Огляд власних екранів апки (апка без
  idle-опитування — через меню, `menu_review`): стан у гостя → апка відкриває екран за файлом-запитом
  (`nbte/c/nbte_dev.hpp`) → аркуш PNG / порівняння з еталоном
- `nbte.emu.menu` — `python3 -m nbte.emu.menu KEY ENTRY... [--out FILE.png]`, клас `Walker` — Прохід меню HMI за
  позиціями без гонок: список домотується догори, кожен крок чекає зміни екрана; знімок екрана в кінці
- `nbte_dev.hpp` — Гачки для огляду екранів з хоста (тільки емулятор).

Запускати з теки `sdk` (або після `pip install .`, або з `PYTHONPATH=<шлях до sdk>`). Шляхи можна перевизначити
змінними середовища:
`IDRIVE_RUNS`, `NBTE_BIMMULATOR`, `NBTE_IDRIVE_WEB`, `IDRIVE_SERIAL0_SOCKET`, `NBTE_GSS_IMAGE`, `NBTE_LLVM_MC`,
`NBTE_GUEST_SSH_PORT`.

Повний цикл підказки в емуляторі, від HU до приборки:

```bash
python3 -m nbte.emu.guest enable
python3 -m nbte.emu.guest upload native/hudsend/build/hudsend /dev/shmem/hudsend   # built by native/hudsend/build.sh
python3 -m nbte.emu.guest run "/dev/shmem/$(python3 -m nbte.nav hudsend right 150 m both)"
python3 -m nbte.emu.frames nav nav.png
```

## Хто використовує

- Кожен репозиторій апки: C-частина через `vendor/nbte/c`, тести на хості через `vendor/nbte`.
- [nbte-installer](https://github.com/nbte-online/nbte-installer): логіка встановлення й формат пакета.
- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) і
  [nbte-emulator](https://github.com/nbte-online/nbte-emulator): `nbte.emu`, `nbte.tilesim`, `nbte.pad`.
  Транспорти приборки в емуляторі (кільце MOST, kombi-sim HTTP) побудовані на `nbte.nav`; шлях до SDK задає
  `NBTE_FRAMEWORK`.

## Вихідні файли

- [c/header_probe.cpp](../nbte/c/header_probe.cpp)

- [cli.py](../nbte/cli.py)
- [lint.py](../nbte/lint.py)
- [labels.py](../nbte/labels.py)
- [theme.py](../nbte/theme.py)
- [check_symbols.py](../nbte/check_symbols.py)
- [emu/guest.py](../nbte/emu/guest.py)
- [emu/frames.py](../nbte/emu/frames.py)
- [emu/menu.py](../nbte/emu/menu.py)
- [emu/screens.py](../nbte/emu/screens.py)
- [emu/tiles.py](../nbte/emu/tiles.py)
- [c/nbte_dev.hpp](../nbte/c/nbte_dev.hpp)

[Документація SDK за темами](README.uk.md)
