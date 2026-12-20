# Картки головного екрана й лічильник дій

[English](home-screen.md)

Зареєструйте [віджет](tiles-and-widgets.uk.md), додайте запис за зразком `apps/weather/res/nbtapp.ini`
і виберіть варіант у меню.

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

## Менеджер віджетів

`CRhmiPadService` зазвичай викликає `CHmiPadManager` зі станом ConnectedDrive 2230.
Приклад із [nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp) разово показує зареєстрований віджет 750
на плитці Communication, зберігаючи вибір ConnectedDrive.

```cpp
nbte::padShowInTile(750, 2162, log);
```

Нуль означає успіх, -1 означає відсутність служби, -2 означає незареєстрований віджет.
`NBTE_HOME_TILE` оголошує одну плитку на плагін. Знайдіть `nbte_home_tile_v1` за дескриптором кожного плагіна
й складіть меню в потоці HMI. Зберігайте рядки й оголошення чинними та перебудуйте реєстр перед вивантаженням
будь-якого плагіна.

- `nbte_tileinfo.h` — Живий рядок плитки застосунку на Home у RAM (`/dev/shmem/nbte/tile/<App>`, зі строком): App
  Installer показує його після назви.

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

## Вихідні файли

- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [c/nbte_hometile.hpp](../nbte/c/nbte_hometile.hpp)
- [c/nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp)
- [c/nbte_tileinfo.h](../nbte/c/nbte_tileinfo.h)
- [c/nbte_attention.h](../nbte/c/nbte_attention.h)
- [attention.py](../nbte/attention.py)

[Документація SDK за темами](README.uk.md)
