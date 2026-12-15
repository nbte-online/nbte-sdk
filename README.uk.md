# nbte-sdk

English: [README.md](README.md)

![Головний екран блока: стокова картка Media поруч з нашими картками Apps і Weather](docs/img/home-cards.png)

*Головний екран в емуляторі: Media стокова, Apps (з лічильником дій, що чекають) і Weather зроблені на цьому SDK.*

Для ШІ-агентів: [AGENTS.md](AGENTS.md) (правила, структура, типові задачі, стиль коду; англійською).

SDK для власних застосунків на BMW NBT Evo (ID6): малювати свій UI, брати дані авто, виходити в інтернет, показувати
своє на приборці та HUD. Плюс клієнт емулятора, щоб усе це тестувати без авто.
Некомерційний проєкт. Чужий код не копіюємо, джерела знань перелічені внизу.

Один пакет на дві мови:

| Частина | Де | Що це |
|---|---|---|
| Python | `nbte/` | Пакет `nbte` (тільки stdlib, Python 3.10+) і команда `nbte`. |
| C/C++ | `nbte/c/` | Заголовки, стартовий код, мінімальна libc і `qnx-build.sh`: збірка під QNX 6.5 ARM звичайними clang + lld, без QNX SDP. Їде всередині pip-пакета. |
| Нативні утиліти | `native/` | `qfetch` — передати файл у блок по TCP, коли немає SSH/SFTP. `hudsend` — повідомлення HUDTerminal (приборка / HUD) по MOST з блока; його везуть HudTach і PlayNav. |
| Тести | `tests/` | Host-тести, авто й емулятор не потрібні. |

```bash
python3 -m pip install .                     # дає модуль nbte і команду nbte
nbte version
python3 -m unittest discover -s tests        # без авто й без емулятора
python3 -m nbte.nav hudsend right 150 m 6wa  # команда для блоку: стрілка на приборці 6WA
```

## Мінімальний застосунок

Повний HMI-плагін: рядок «Minimal» у My Vehicle > Apps відкриває екран, кнопка якого рахує натискання.
[`examples/minimal/src/minimal_app.cpp`](examples/minimal/src/minimal_app.cpp):

```cpp
#include "nbte_plugin.hpp"
#include "nbte_apps.hpp"

bool onPress(const bmw::Parcel&) {
    static unsigned presses;
    char text[64];
    snprintf(text, sizeof text, "Pressed %u times", ++presses);
    nbte::app()->updateModel(31, text);          // raDataModel 31, shown by a label
    return true;
}

bool start(bmw::PluginApp* app) {
    nbte::onAction(app, 21, &onPress);           // raAction 21, sent by the button
    app->updateModel(31, "Hello from Minimal");
    return true;
}

NBTE_OPEN_SCREEN(nbte::app(), 60)                // the Apps list opens the screen: <focusEvent id="60">
NBTE_PLUGIN("Minimal", &start, 0)
```

Сам екран описано в [`res/Minimal.xml`](examples/minimal/res/Minimal.xml), поруч
[`Minimal.manifest`](examples/minimal/res/Minimal.manifest), [`nbtapp.ini`](examples/minimal/res/nbtapp.ini) і
[`build.sh`](examples/minimal/build.sh). [`nbte/c/nbte_plugin.hpp`](nbte/c/nbte_plugin.hpp) ховає точку входу плагіна
і дає лог, обробники й таймери. По прикладу на кожну можливість (таймер, своє малювання, …):
[`examples/`](examples/README.uk.md).

## Пов'язані репозиторії

| Репозиторій | Навіщо |
|---|---|
| [nbte-devtools](https://github.com/nbte-online/nbte-devtools) | **Рекомендуємо поставити поруч із SDK.** Симулятор плиток (малює плитку головного меню на ПК приблизно за секунду), читач специфікацій стокових віджетів, `hmictl` (перезавантажити один плагін у живому HMI) і `otftrace` (трасування HMI), керування HMI і пошук падінь в емуляторі. |
| [nbte-emulator](https://github.com/nbte-online/nbte-emulator) | Запускає HMI NBT Evo в QEMU, щоб тестувати апку без авто. Працює з теки `psdzdata` встановленого E-Sys / ISTA або з дампа прошивки власного блоку (ні те, ні інше не входить у репозиторій). `nbte.emu` (нижче) — його клієнт. |
| [nbte-installer](https://github.com/nbte-online/nbte-installer) | App Installer для власників авто: ставить апки по SSH з бекапом, перевіркою sha256 і відкатом. |
| Репозиторії апок | Робочі приклади всього, що нижче, по репозиторію на апку: [apps-menu](https://github.com/nbte-online/nbte-apps-menu), [deck](https://github.com/nbte-online/nbte-deck), [heroswap](https://github.com/nbte-online/nbte-heroswap), [hudtach](https://github.com/nbte-online/nbte-hudtach), [netlink](https://github.com/nbte-online/nbte-netlink), [playnav](https://github.com/nbte-online/nbte-playnav), [rcbridge](https://github.com/nbte-online/nbte-rcbridge), [rcdash](https://github.com/nbte-online/nbte-rcdash), [uilab](https://github.com/nbte-online/nbte-uilab), [weather](https://github.com/nbte-online/nbte-weather). |

Кожен репозиторій апки містить копію цього SDK у `vendor/nbte`, тож збирається сам по собі.

SSH на блоці відкриває власник. Підписи BMW, FSC і ключі SDK не чіпає. Усе, що пише на авто, тримає правило
«бекап → запис → перевірка sha256 → відкат».

## Бік C/C++ (`nbte/c/`)

| Файл | Що це |
|---|---|
| `qnx-build.sh` | Функції `qnx_exe OUT SRC…` і `qnx_plugin OUT SONAME SRC…`. Підключається через `source`. |
| `bmw_pluginapp.hpp` | Оголошення частини RHMI-фреймворку BMW, яку використовують плагіни. Тільки оголошення. |
| `qnxmini.h`, `crt0.S`, `aeabi.c` | Мінімум libc QNX, стартовий код, арифметичні хелпери. |
| `nbte_plugin.hpp` | Точка входу плагіна одним макросом (`NBTE_PLUGIN`), плюс лог, обробники дій / екранів, таймери, PNG у image. |
| `nbte_bus.hpp` | nbus: виклики між нашими модулями. |
| `nbte_pad.hpp` | Вміст плитки головного меню. |
| `nbte_tilestate.hpp` | У якій плитці головного екрана малюються pad'и плагінів (runtime-патч запущеного HMI). |
| `nbte_draw.h`, `nbte_draw.c` | Власне 2D-малювання + PNG-кодер. Без libc, без float. |
| `nbte_ttf.h`, `nbte_ttf.c` | Текст TrueType на `NbteCanvas`: цілочисельний растеризатор, кеш гліфів. Шрифт читається з блоку під час роботи, у пакети не йде. |
| `nbte_screen.h`, `nbte_screen.c` | Власне повноекранне вікно поверх HMI (рівень UI 3): усі кастомні інтерфейси малюються через нього. Лише QNX. |
| `nbte_dev.hpp` | Гачки для огляду екранів з хоста (тільки емулятор). |
| `nbte_apps.hpp` | Один наш застосунок відкриває екран іншого (список «Apps»). |
| `nbte_gps.h`, `nbte_gps_cds.hpp` | GPS-позиція авто в RAM (`/dev/shmem/nbte/gps`): один плагін публікує, читає будь-який застосунок (з містом із карти). |
| `nbte_drive.h`, `nbte_drive_cds.hpp` | Режим руху (COMFORT / SPORT / ECO PRO) у RAM (`/dev/shmem/nbte/drive`), той самий підхід. |
| `header_probe.cpp` | Плагін-проба, що торкається кожного оголошення заголовка; його збирає `python3 -m nbte.check_symbols`. |

`python3 -m nbte.check_symbols [PLUGIN…]` перевіряє, що кожен символ, який імпортує плагін, є в бібліотеках прошивки.
Тулчейн (clang, lld) шукається в `nbte/c/.toolchain` або через `QNX_LLVM_BIN`.

## Чотири напрямки

| Напрямок | Що є | Де |
|---|---|---|
| **Свій UI в iDrive** (стоковими віджетами і своїм малюванням) | HMI-плагіни: рядок у My Vehicle / ConnectedDrive, свої екрани | `nbte/c` (`bmw_pluginapp.hpp`, `qnx-build.sh`), [heroswap](https://github.com/nbte-online/nbte-heroswap), [netlink](https://github.com/nbte-online/nbte-netlink), [deck](https://github.com/nbte-online/nbte-deck), [weather](https://github.com/nbte-online/nbte-weather) |
| **Дані авто** | 6WB PDU-слоти (годинник, одометр, температура, передача), 236 вхідних повідомлень приборки, GPS-позиція з HU, OBD через шлюз (тільки читання) | [rcbridge](https://github.com/nbte-online/nbte-rcbridge) (OBD через шлюз), [rcdash](https://github.com/nbte-online/nbte-rcdash) (дані RaceChrono на плитці), [weather](https://github.com/nbte-online/nbte-weather) (GPS-позиція з HU) |
| **Інтернет** | en5 (ASIX USB-Ethernet), BT PAN з телефону (PANU), перевірка мережі в NetLink | [netlink](https://github.com/nbte-online/nbte-netlink) |
| **Приборка і HUD** | Свої підказки навігації (стрілка + відстань) на 6WB, HUD 6WB і 6WA; малює сама прошивка приборки через MOST HUDTerminal | `nbte.hudterm`, `nbte.nav`, [hudsend](native/hudsend), [playnav](https://github.com/nbte-online/nbte-playnav) |

## Пакет `nbte`

Модулі для авто — це чиста логіка, без I/O. Їх можна використовувати і на ПК, і в інсталері.

| Модуль | Що робить |
|---|---|
| `nbte.iap2` | iAP2 route guidance (CarPlay): розбір потоку телефона у підказки для `nbte.nav`; синтетична поїздка для тестів; C-двійник у [playnav](https://github.com/nbte-online/nbte-playnav), таблиці для нього — `python3 -m nbte.nav c-header` |
| `nbte.hudterm` | Протокол HUDTerminal (FBlock 0x82): інстанси, коди операцій і функцій, формат аргументів [hudsend](native/hudsend) (`INST:FKT[:OP]:HEX`) |
| `nbte.kilist` | Список на приборці 6WB всередині тахометра (MOST FBlock 0xCA KIList): `window` (3 рядки + курсор), `title` (два рядки тексту), `off`; перевірено в емуляторі; [playnav](https://github.com/nbte-online/nbte-playnav) показує там свій медіасписок |
| `nbte.nav` | Підказки навігації: стрілки, профілі 6WB / 6WB-HUD / 6WA, послідовності show/hide. CLI: `dump`, `hudsend`, `hudsend-hide` |
| `nbte.png` | Мінімальний PNG-енкодер і crop, тільки stdlib |
| `nbte.lineicon` | Іконки рядків меню у штатному стилі ID6 (білий контур, 48 px) для бази картинок застосунку і `<entryButton imageModel>` |
| `nbte.bus` | **nbus** — єдиний контракт, яким наші модулі говорять між собою (нижче). Framing — чиста логіка, сокети/файли — тонкий I/O |

## Плитка головного меню (pad)

C++-сторона: `nbte/c/nbte_pad.hpp` (`nbte::PadRow`) — один рядок клітинок у стоковий pad-віджет; рецепт і список
віджетів у шапці файлу, приклад — [weather](https://github.com/nbte-online/nbte-weather). Параметри віджетів прошивки: `padspec/padspec.py` у [nbte-devtools](https://github.com/nbte-online/nbte-devtools).

## Застосунок у списку «Apps» замість власного рядка меню

My Vehicle лишається коротким: наші застосунки без природного місця відкриваються з одного списку — застосунку `Apps`.
Рецепт у шапці `nbte/c/nbte_apps.hpp`: застосунок експортує свій головний екран через `NBTE_OPEN_SCREEN(app, event)`,
його XML-вхід чіпляється до стокового головного меню (`applicationType="Custom" insertStateID="3"`), тож власного
рядка немає, а в `nbtapp.ini` стоять `title=...`, `apps_list=yes` і `requires=apps-menu`, і інсталер спершу ставить
`Apps`. `Apps` сам знаходить встановлені застосунки з `apps_list` (`nbte::listApps`): для нового застосунку в `Apps`
нічого не змінюється. Інший застосунок може відкрити будь-який через `nbte::openApp("Name")`. Так у списку стоять і
приклади SDK. Приклад і перевірки: [apps-menu](https://github.com/nbte-online/nbte-apps-menu). Перевірено лише в емуляторі,
на авто ще ні.

## Власна картка на головному екрані

App Installer (Deck >= 1.6.14) додає до чотирьох карток після шести стокових, а застосунок оголошує свою картку в
`nbtapp.ini`, по рядку на кожен свій pad:
`card=<card>|<pad id>|<variant>[|<file>:<key>]`, наприклад
`card=Weather|950|Weather|/dev/shmem/weather/current.txt:place`. Рядки з однаковим `<card>` дають одну картку;
`<variant>` — це її рядок в Options > Contents of main menu (разом з Hide), а кожен оголошений pad також пропонується
для стокової картки ConnectedDrive. `<pad id>` — це `<pad>` з XML застосунку, зареєстрований як для плитки
ConnectedDrive. Назва картки — `<card>` або значення `key=` у `<file>`, якщо воно є й непорожнє (картка погоди показує
місто). Натискання на картку відкриває застосунок (`NBTE_OPEN_SCREEN`). Deck читає рядки через `nbte::listCards`
(`nbte/c/nbte_apps.hpp`) і пам'ятає, яка картка яка, у `/var/opt/nbtdeck/cards`, тож новий застосунок ніколи не
зсуває наявну картку. Приклади: Weather, Apps, PlayNav. Перевірено лише в емуляторі, на авто ще ні.

## Очікувані дії

Застосунок повідомляє про налаштування, дозволи, помилки чи оновлення через файл
`/var/opt/nbte/attention/<AppFolder>.txt`. Назва теки застосунку містить лише латинські літери ASCII,
цифри, дефіс або підкреслення. Один автор на застосунок записує `<AppFolder>.txt.tmp` і атомарно
перейменовує його на кінцевий файл. Перший рядок містить десяткову кількість дій (0..99), другий,
необов’язковий, пояснює причину англійською (до 40 друкованих символів ASCII). Роздільник рядків — LF.
Читач обмежує значення діапазоном, ігнорує некоректні дані та зайві рядки. Нуль або відсутній файл
означає, що дій немає.

У C/C++ (`nbte/c/nbte_attention.h`) є `nbte_attention_set("Weather", 1, "Choose a city")`,
`nbte_attention_read(app, &count, reason, sizeof reason)` і `nbte_attention_clear(app)`.
У Python (`nbte.attention`) є `write(app, count, reason)`, `read(app)` з результатом `(count, reason)`,
`parse(text)` і `clear(app)`. Deck сам додає одиницю за новішу версію в каталозі, тому не враховуйте
її повторно. Плитка Apps на головному екрані показує суму цих файлів для встановлених застосунків разом з оновленнями,
які знайшов Deck (це число Deck тримає в `/var/opt/nbtdeck/aa_updates`).

## nbus — зв'язок між модулями

`nbte.bus` (Python) + `nbte/c/nbte_bus.hpp` (C/C++) — один дротовий кадр для обох сторін: 4 байти BE-довжини, далі
JSON `{"m":method,"a":args}` (запит) / `{"ok":true,"r":...}` або `{"ok":false,"e":...}` (відповідь). Два патерни:

- **call** (request/response, «gRPC-аналог») — короткоживуче TCP-з'єднання на `127.0.0.1:<port>`, один запит → одна
  відповідь. `bus.call(port, method, args)` ↔ `bus.serve(handlers)`; у C — `nbus_call(...)`. Для команд між процесами.
- **state** (pub/sub останнього значення) — продюсер атомарно перезаписує файл одним кадром (один `write()` + `ftruncate`,
  **без** `rename()` — бо `/dev/shmem` на QNX 6.5 його не має), консументи читають поточне. `bus.publish_state`/`read_state`
  ↔ `nbus_state_write`/`nbus_state_read`. Для останнього статусу (те, що [netlink](https://github.com/nbte-online/nbte-netlink) і так робить зі `screen.txt`).

```bash
python3 -m unittest discover -s tests            # +19 тестів bus (framing, call по loopback, state, capabilities)
python3 -m unittest tests.test_nbus_interop   # C-клієнт <-> Python-сервер, однаковий wire
python3 -m nbte.bus echo-serve 50055 &           # ручна перевірка: ping/echo endpoint
python3 -m nbte.bus call 50055 echo '{"x":1}'
```

### Можливості (capabilities): залежності між модулями

Хто кому потрібен, кожен застосунок пише в `res/nbtapp.ini` (`provides=` / `requires=` / `optional=`, назви можливостей
через кому). Інсталер за цими полями ставить залежності й попереджає перед видаленням. nbus дає те
саме під час роботи, і правило тут одне: **назва можливості = адреса в nbus**.

- Провайдер щоцикла публікує state-файл `/dev/shmem/nbte/<можливість>`: `bus.provide(cap, args)` ↔ `nbus_provide(cap, json)`.
  Поле `"ts"` додається саме.
- Споживач читає: `bus.use(cap)` ↔ `nbus_use(cap, ...)`. Отримав `None` / від'ємний код (провайдера немає, він ще
  не опублікував або його значення старше за 120 с) — **деградує**: працює без цього або робить роботу сам. Так виходить
  опціональна залежність без падінь.
- `NBTE_CAPS` перевизначає теку (тести, емулятор). Ручна перевірка: `python3 -m nbte.bus use internet`.

Живий приклад — `internet`. Інтернет потрібен не всім, але хто пише `requires=internet` або `optional=internet`,
отримує до нього доступ: NetLink (`provides=internet`) знаходить io-pkt стек, через який зараз є інтернет, і публікує
`{"online","stack","dns","local_ip","public_ip","ts"}`. Weather бере цей стек через `nbus_internet_stack()` (стек
`default` → без `SOCK`). Без NetLink Weather у мережу не ходить і показує «No internet (NetLink)». Інсталер для `requires=internet` ставить
NetLink як залежність і окремо показує «потрібно на місці: інтернет у блоці».

На блоці повідомлення відправляє [hudsend](native/hudsend). Це DSI-клієнт `DSYSMOSTServer`, він сам чекає на ResultAck
і повертає код виходу 0 / 1 / 2 / 3.

```bash
python3 -m nbte.nav hudsend right 150 m both   # -> hudsend 0:220:0020 ... (вставити на блоці)
python3 -m nbte.nav hudsend-hide 6wa           # -> hudsend 0:204:000100
```

## Dev-інструменти емулятора: `nbte.emu`

Тільки для [nbte-emulator](https://github.com/nbte-online/nbte-emulator) (головний блок + приборка 6WB у QEMU), до авто не застосовуються. Тут лише читання: брейкпоінти, читання
регістрів і пам'яті, single-step. Запис регістрів або виклик функцій у госте не робимо ніколи.
Адресу 0x804BD1F4 модуль відмовляється трасувати.

| Модуль | CLI | Що робить |
|---|---|---|
| `nbte.emu.runs` | `python3 -m nbte.emu.runs` | Живі run-теки HU і 6WB, URL kombi-sim та idrive-web |
| `nbte.emu.frames` | `cluster\|hud\|hmi\|nav [OUT.png]` | Кадр дисплея з idrive-web у PNG (`nav` = центр приборки) |
| `nbte.emu.guest` | `enable`, `run CMD`, `upload LOCAL REMOTE` | Shell блоку: inetd через serial-shell + hostfwd 2222, далі ssh |
| `nbte.emu.gdb` | `break TIMEOUT ADDR...`, `trace SECONDS ADDR...` | Read-only gdbstub живого 6WB через QMP |
| `nbte.emu.qmp` | (бібліотека) | Одна команда QMP або монітора до запущеного QEMU; нею користуються всі інструменти |
| `nbte.emu.gss` | `dis`, `sym`, `addr`, `xref`, `dref`, `str` | Статичний аналіз прошивки 6WB (символи з самого образу, llvm-mc) |
| `nbte.emu.sixwb` | `hudgate`, `read ADDR N` | RAM живого 6WB (vehicle.ram): входи HUD-гейта навігації |
| `nbte.emu.tiles` | бібліотека (`review`, `show`, `bring`) | Огляд плиток головного меню: стан у гостя → PNG плитки / аркуш / порівняння з еталоном; `bring` сам знаходить плитку і вибирає pad |
| `nbte.emu.screens` | бібліотека (`review`, `text_review`, `menu_review`) | Огляд власних екранів апки (апка без idle-опитування — через меню, `menu_review`): стан у гостя → апка відкриває екран за файлом-запитом (`nbte/c/nbte_dev.hpp`) → аркуш PNG / порівняння з еталоном |
| `nbte.labels` | `python3 -m nbte.labels apps/*/res/*.xml`; `width`, `fits`, `clipped`, `hidden_rows`, `repeated_ids` | Перевірка XML екранів апки на хості (без емулятора, мить): тексти label, що їх обріже екран (місце 658 px шрифтом HMI 40 px, ширини символів один раз виміряні зі шрифту прошивки в локальний `work/fonts/label-advances.json`, не поширюється), рядки нижче 6-го, до яких не докрутити (label не бере фокус; після останньої кнопки видно ще один рядок), і id компонентів, ужиті двічі (HMI падає на вивантаженні плагіна). `nbte dev` запускає її першим кроком |
| `nbte.emu.menu` | `python3 -m nbte.emu.menu KEY ENTRY... [--out FILE.png]`, клас `Walker` | Прохід меню HMI за позиціями без гонок: список домотується догори, кожен крок чекає зміни екрана; знімок екрана в кінці |
| `nbte.tilesim`, `nbte.tilesim.preview` | `tilesim/tilesim.py draw WIDGET Param=...` ([nbte-devtools](https://github.com/nbte-online/nbte-devtools)); `preview.main(...)` для апки | Пререндер плитки головного меню на хості (~1 с, без емулятора): фон з реального кадру, шрифт HMI, виміряні розкладки 5 стокових віджетів; аркуші станів апки з її шаблонів |

Запускати з теки `sdk` (або після `pip install .`, або з `PYTHONPATH=<шлях до sdk>`). Шляхи можна перевизначити змінними середовища:
`IDRIVE_RUNS`, `NBTE_BIMMULATOR`, `NBTE_IDRIVE_WEB`, `IDRIVE_SERIAL0_SOCKET`, `NBTE_GSS_IMAGE`, `NBTE_LLVM_MC`,
`NBTE_GUEST_SSH_PORT`.

Повний цикл підказки в емуляторі, від HU до приборки:

```bash
python3 -m nbte.emu.guest enable
python3 -m nbte.emu.guest upload native/hudsend/build/hudsend /dev/shmem/hudsend   # збирає native/hudsend/build.sh
python3 -m nbte.emu.guest run "/dev/shmem/$(python3 -m nbte.nav hudsend right 150 m both)"
python3 -m nbte.emu.frames nav nav.png
```

## Хто використовує

- Кожен репозиторій апки (вище): C-частина через `vendor/nbte/c`, тести на хості через `vendor/nbte`.
- [nbte-installer](https://github.com/nbte-online/nbte-installer): `nbte.install` і формат пакета.
- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) і [nbte-emulator](https://github.com/nbte-online/nbte-emulator): `nbte.emu`, `nbte.tilesim`, `nbte.pad`.
  Транспорти приборки в емуляторі (кільце MOST, kombi-sim HTTP) побудовані на `nbte.nav`; шлях до SDK задає
  `NBTE_FRAMEWORK`.

## Подяки та джерела знань

Протокол HUDTerminal взято з публічних досліджень st1ng, PirouetteFlip, Sq00ky, JayJay3071 і andytrofimov.
Структура HMI-плагінів — з ID6Term. Емулятор — bimmulator.
Ліцензії цих проєктів (PolyForm Noncommercial / без ліцензії) не дозволяють копіювати код, тому ми його не
копіюємо: беремо лише факти й пишемо свою реалізацію.

## Ліцензія

MIT (див. LICENSE): користуйся, змінюй, випускай застосунки на ньому, зокрема комерційні. Збережи рядок копірайту.
