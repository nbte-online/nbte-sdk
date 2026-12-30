# nbte-sdk

English: [README.md](README.md)

![Головний екран блока: стокова картка Media поруч з нашими картками Apps і Weather](docs/img/home-cards.png)

*Головний екран в емуляторі: Media стокова, Apps (з лічильником дій, що чекають) і Weather зроблені на цьому SDK.*

Для ШІ-агентів: [AGENTS.md](AGENTS.md) (правила, структура, типові задачі, стиль коду; англійською).

SDK для власних застосунків на BMW NBT Evo (ID6): малювати свій UI, брати дані авто, виходити в інтернет, показувати
своє на приборці та HUD. Плюс клієнт емулятора, щоб усе це тестувати без авто.
Некомерційний проєкт. Чужий код не копіюємо, джерела знань перелічені внизу.

Один пакет на дві мови:

- Python — `nbte/` — Пакет `nbte` (тільки stdlib, Python 3.10+) і команда `nbte`.
- C/C++ — `nbte/c/` — Заголовки, стартовий код, мінімальна libc і `qnx-build.sh`: збірка під QNX 6.5 ARM звичайними
  clang + lld, без QNX SDP. Їде всередині pip-пакета.
- Нативні утиліти — `native/` — `qfetch` — передати файл у блок по TCP, коли немає SSH/SFTP. `hudsend` —
  повідомлення HUDTerminal (приборка / HUD) по MOST з блока; його везуть HudTach і PlayNav.
- Тести — `tests/` — Host-тести, авто й емулятор не потрібні.

```bash
python3 -m pip install .                     # gives the nbte module and the nbte command
nbte version
python3 -m unittest discover -s tests        # no car, no emulator
python3 -m nbte.nav hudsend right 150 m 6wa  # command line for the head unit: an arrow on the 6WA cluster
```

## Стан (2026-12-20)

- Працює на авто: підказки й картинки на приборці 6WA і HUD (HUDTerminal), передача й оберти з даних авто,
  картинка на екрані HMI, яку змінює застосунок (`updateModel(Image)`).
- На авто ще не перевірено: власні екрани в штатних списках iDrive.

## [Документація SDK за темами](docs/README.uk.md)

- [Збірка застосунку й реєстрація плагіна](docs/app-and-plugin.uk.md)
- [Вміст плитки зі штатним віджетом](docs/tiles-and-widgets.uk.md)
- [Опис і відкриття екранів HMI](docs/hmi-states.uk.md)
- [Виконання коду в потоці HMI та зміна плиток у пам’яті](docs/runtime-patches.uk.md)
- [Картки головного екрана й лічильник дій](docs/home-screen.uk.md)
- [Дані авто й обмін повідомленнями через nbus](docs/car-data.uk.md)
- [Навігація та медіа на HUD і панелі приладів](docs/hud-and-cluster.uk.md)
- [Перевірки на комп’ютері та в емуляторі](docs/emulator-and-tools.uk.md)
- [Вебзастосунок: сторінка, скрипт і дані авто](docs/web-apps.uk.md)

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

- [nbte-devtools](https://github.com/nbte-online/nbte-devtools) — **Рекомендуємо поставити поруч із SDK.** Симулятор
  плиток (малює плитку головного меню на ПК приблизно за секунду), читач специфікацій стокових віджетів, `hmictl`
  (перезавантажити один плагін у живому HMI) і `otftrace` (трасування HMI), керування HMI і пошук падінь в
  емуляторі.
- [nbte-emulator](https://github.com/nbte-online/nbte-emulator) — Запускає HMI NBT Evo в QEMU, щоб тестувати апку
  без авто. Працює з теки `psdzdata` встановленого E-Sys / ISTA або з дампа прошивки власного блоку (ні те, ні інше
  не входить у репозиторій). `nbte.emu` — його клієнт.
- [nbte-installer](https://github.com/nbte-online/nbte-installer) — App Installer для власників авто: ставить апки
  по SSH з бекапом, перевіркою sha256 і відкатом.
- Репозиторії апок — Робочі приклади цих можливостей, по репозиторію на апку:
  [apps-menu](https://github.com/nbte-online/nbte-apps-menu), [deck](https://github.com/nbte-online/nbte-deck),
  [enginemon](https://github.com/nbte-online/nbte-enginemon),
  [heroswap](https://github.com/nbte-online/nbte-heroswap), [hudtach](https://github.com/nbte-online/nbte-hudtach),
  [netlink](https://github.com/nbte-online/nbte-netlink), [playnav](https://github.com/nbte-online/nbte-playnav),
  [rcbridge](https://github.com/nbte-online/nbte-rcbridge), [rcdash](https://github.com/nbte-online/nbte-rcdash),
  [uilab](https://github.com/nbte-online/nbte-uilab), [weather](https://github.com/nbte-online/nbte-weather).

Кожен репозиторій апки містить копію цього SDK у `vendor/nbte`, тож збирається сам по собі.

SSH на блоці відкриває власник. Підписи BMW, FSC і ключі SDK не чіпає. Усе, що пише на авто, тримає правило
«бекап → запис → перевірка sha256 → відкат».

## Подяки та джерела знань

Протокол HUDTerminal взято з публічних досліджень st1ng, PirouetteFlip, Sq00ky, JayJay3071 і andytrofimov.
Структура HMI-плагінів — з ID6Term. Емулятор — bimmulator.
Ліцензії цих проєктів (PolyForm Noncommercial / без ліцензії) не дозволяють копіювати код, тому ми його не
копіюємо: беремо лише факти й пишемо свою реалізацію.

## Ліцензія

MIT (див. LICENSE): користуйся, змінюй, випускай застосунки на ньому, зокрема комерційні. Збережи рядок копірайту.

## Контакт

Питання, ідеї, помилки: info@nbte.online. Встановити застосунки в авто: [nbte.online](https://nbte.online).
