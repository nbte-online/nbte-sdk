# Приклади SDK

English: [README.md](README.md)

Кожна тека — повний застосунок: код, XML застосунку, маніфест, `nbtapp.ini` і `build.sh`. Почни з
[minimal](minimal): скопіюй теку, перейменуй чотири файли `Minimal` та ім'я в `NBTE_PLUGIN(...)` і дай запису в XML
власний `entryButtonFocusID`. Кожен приклад — рядок у списку `Apps` (My Vehicle > Apps), а не в самому My Vehicle:
`apps_list=yes` у `nbtapp.ini`, `NBTE_OPEN_SCREEN` у коді (див. `nbte/c/nbte_apps.hpp`).

| Приклад | Що показує | Файли |
|---|---|---|
| [minimal](minimal) | Рядок у My Vehicle > Apps, екран з текстом і кнопкою; натискання доходить до застосунку, застосунок міняє текст | [minimal_app.cpp](minimal/src/minimal_app.cpp), [Minimal.xml](minimal/res/Minimal.xml) |
| [timer](timer) | Відкладена робота в потоці застосунку (`nbte::Timer`), екран показано / сховано (`nbte::onScreen`): лічильник, що йде лише поки екран відкритий | [timer_app.cpp](timer/src/timer_app.cpp), [Timer.xml](timer/res/Timer.xml) |
| [image](image) | Своє малювання в HMI: прилад, намальований `nbte_draw`, закодований у PNG і показаний у компоненті image | [image_app.cpp](image/src/image_app.cpp), [Image.xml](image/res/Image.xml) |
| [hello](hello) | Нативна програма QNX (без HMI): форма демона-помічника застосунку | [hello.c](hello/hello.c) |

Збірка (потрібні тулчейн і бібліотеки прошивки, див. `nbte/c/qnx-build.sh`):

```bash
examples/minimal/build.sh              # -> examples/minimal/build/Minimal-package
```

Зібрана тека — звичайна тека застосунку: в емулятор її ставить
`devtools/nbtdev/nbt_dev.py deploy Minimal --from examples/minimal/build/Minimal-package --hot` (nbte-devtools), в авто —
App Installer. Лог застосунок пише в `/dev/shmem/<Name>-app.log`.

`tests/test_examples.py` перевіряє кожен приклад: код, XML, маніфест і `nbtapp.ini` узгоджені, а де встановлено
тулчейн — приклад збирається і кожен імпортований символ є в прошивці.

## Ще без прикладу

Це працює в застосунках; поки немає окремого прикладу, взірець — застосунок.

| Можливість | Заголовок / модуль | Застосунок |
|---|---|---|
| Плитка головного меню (pad) | `nbte/c/nbte_pad.hpp` | [weather](https://github.com/nbte-online/nbte-weather) |
| Один застосунок відкриває екран іншого | `nbte/c/nbte_apps.hpp` | [apps-menu](https://github.com/nbte-online/nbte-apps-menu) |
| Виклики між своїми модулями (nbus) | `nbte/bus.py`, `nbte/c/nbte_bus.hpp` | [netlink](https://github.com/nbte-online/nbte-netlink) |
| Списки, слайдери, шкали, кільце очікування | `nbte/c/bmw_pluginapp.hpp` | [uilab](https://github.com/nbte-online/nbte-uilab) |
| Підказки навігації на приборці й HUD | `nbte.nav`, `nbte.hudterm` | [hudsend](https://github.com/nbte-online/nbte-hudsend) |
| Список приборки (KIList) | `nbte.kilist` | [playnav](https://github.com/nbte-online/nbte-playnav) |
