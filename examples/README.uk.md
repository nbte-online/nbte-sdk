# Приклади SDK

English: [README.md](README.md)

Кожна тека — повний застосунок: код, XML застосунку, маніфест, `nbtapp.ini` і `build.sh`. Почни з
[minimal](minimal): скопіюй теку, перейменуй чотири файли `Minimal` та ім'я в `NBTE_PLUGIN(...)` і дай запису в XML
власний `entryButtonFocusID`. Кожен приклад — рядок у списку `Apps` (My Vehicle > Apps), а не в самому My Vehicle:
`apps_list=yes` у `nbtapp.ini`, `NBTE_OPEN_SCREEN` у коді (див. `nbte/c/nbte_apps.hpp`).

| Приклад | Що показує | Файли |
|---|---|---|
| [minimal](minimal/README.uk.md) | Рядок у My Vehicle > Apps, екран з текстом і кнопкою; натискання доходить до застосунку, застосунок міняє текст | [minimal_app.cpp](minimal/src/minimal_app.cpp), [Minimal.xml](minimal/res/Minimal.xml) |
| [timer](timer/README.uk.md) | Відкладена робота в потоці застосунку (`nbte::Timer`), екран показано / сховано (`nbte::onScreen`): лічильник, що йде лише поки екран відкритий | [timer_app.cpp](timer/src/timer_app.cpp), [Timer.xml](timer/res/Timer.xml) |
| [attention](attention) | Лічильник дій, що потребують уваги в Apps | [C++][att-src], [XML][att-xml] |
| [cardata](cardata) | Режим руху, швидкість, курс і стан GPS | [C++][car-src], [XML][car-xml] |
| [list](list/README.uk.md) | Список, який апка заповнює під час роботи, натиснутий рядок доходить до апки, слайдер (gauge), значення якого апка читає | [C++][list-src], [XML][list-xml] |
| [image](image/README.uk.md) | Своє малювання в HMI: прилад, намальований `nbte_draw`, закодований у PNG і показаний у компоненті image | [image_app.cpp](image/src/image_app.cpp), [Image.xml](image/res/Image.xml) |
| [bus](bus) | Кнопка HMI викликає метод демона через nbus. Таймер читає лічильник | [Bus][bus-app], [busd][bus-src] |
| [hud](hud/README.uk.md) | Показати стрілку й відстань на HUD через hudsend та прочитати код завершення | [Hud](hud/src/hud_app.cpp) |
| [clusterlist](clusterlist/README.uk.md) | Список усередині тахометра 6WB (`nbte_kilist.h`), який плагін надсилає через hudsend (`nbte_hudsend.hpp`) | [ClusterList](clusterlist/src/clusterlist_app.cpp) |
| [hello](hello/README.uk.md) | Нативна програма QNX (без HMI): форма демона-помічника застосунку | [hello.c](hello/hello.c) |
| [home](home/README.uk.md) | Власний головний екран: сітка плиток встановлених застосунків, яку малює нативна програма у своєму вікні замість HMI (`nbte_overlay`); плагін перетворює крутилку на фокус і відкриває натиснутий застосунок (`nbte::listApps`, `nbte::openApp`) | [home_app.cpp](home/src/home_app.cpp), [home.c](home/src/home.c), [Home.xml](home/res/Home.xml) |
| [tile](tile/README.uk.md) | Плитка головного меню (pad), яку малює стоковий віджет (`nbte::PadRow`, `nbte_pad.hpp`), її рядок в Options > Contents of main menu, дотик, що відкриває екран застосунку, і власна картка на головному екрані (`card=` у `nbtapp.ini`); архіви TextDB / ImageDB з `res/make_db.py` | [tile_app.cpp](tile/src/tile_app.cpp), [Tile.xml](tile/res/Tile.xml), [make_db.py](tile/res/make_db.py) |
| [tachometer](tachometer/README.uk.md) | Вебзастосунок: сторінка з обертами, передачею і швидкістю з `nbte.js`, список на приборці, без плагіна й компілятора ([вебзастосунки](../docs/web-apps.uk.md)) | [tachometer.js](tachometer/Tachometer/tachometer.js), [index.html](tachometer/Tachometer/index.html) |

[att-src]: attention/src/attention_app.cpp
[att-xml]: attention/res/Attention.xml
[car-src]: cardata/src/cardata_app.cpp
[car-xml]: cardata/res/CarData.xml
[bus-app]: bus/src/bus_app.cpp
[bus-src]: bus/src/busd.c
[list-src]: list/src/list_app.cpp
[list-xml]: list/res/List.xml

Збірка (потрібні тулчейн і бібліотеки прошивки, див. `nbte/c/qnx-build.sh`):

```bash
examples/minimal/build.sh              # -> examples/minimal/build/Minimal-package
```

Зібрана тека — звичайна тека застосунку: в емулятор її ставить
`devtools/nbtdev/nbt_dev.py deploy Minimal --from examples/minimal/build/Minimal-package --hot` (nbte-devtools), в авто —
App Installer. Лог застосунок пише в `/dev/shmem/<Name>-app.log`.

`tests/test_examples.py` перевіряє кожен приклад: код, XML, маніфест і `nbtapp.ini` узгоджені, а де встановлено
тулчейн — приклад збирається і кожен імпортований символ є в прошивці.
