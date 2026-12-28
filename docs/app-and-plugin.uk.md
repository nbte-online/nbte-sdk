# Збірка застосунку й реєстрація плагіна

[English](app-and-plugin.md)

Почніть із [Minimal](../examples/minimal/src/minimal_app.cpp). Кнопка рахує натискання.

1. Точку входу плагіна залиште в `src/minimal_app.cpp`, а екран, маніфест і налаштування в
   [res](../examples/minimal/res). Звірте ідентифікатори дії й моделі з [XML](hmi-states.uk.md).
2. Запустіть `bash examples/minimal/build.sh` з `sdk/`. Скрипт збере `Minimal`, `Minimal.xml`,
   `Minimal.manifest` і `nbtapp.ini` в `examples/minimal/build/Minimal-package`.
3. Відкрийте My Vehicle > Apps > Minimal. Натисніть кнопку, щоб оновити напис.

Фрагмент [examples/minimal/build.sh](../examples/minimal/build.sh) після визначення `SDK` і створення `build/`

```bash
source "$SDK/nbte/c/qnx-build.sh"
qnx_plugin build/Minimal libMinimal.so src/minimal_app.cpp
```

- `qnx-build.sh` — Функції `qnx_exe OUT SRC…` і `qnx_plugin OUT SONAME SRC…`. Підключається через `source`.
- `bmw_pluginapp.hpp` — Оголошення частини RHMI-фреймворку BMW, яку використовують плагіни. Тільки оголошення.
- `qnxmini.h`, `crt0.S`, `aeabi.c` — Мінімум libc QNX, стартовий код, арифметичні хелпери.
- `nbte_plugin.hpp` — Точка входу плагіна одним макросом (`NBTE_PLUGIN`), плюс лог, обробники дій / екранів,
  таймери, PNG у image.
- **Свій UI в iDrive** (стоковими віджетами і своїм малюванням) — HMI-плагіни: рядок у My Vehicle / ConnectedDrive,
  свої екрани — `nbte/c` (`bmw_pluginapp.hpp`, `qnx-build.sh`),
  [heroswap](https://github.com/nbte-online/nbte-heroswap), [netlink](https://github.com/nbte-online/nbte-netlink),
  [deck](https://github.com/nbte-online/nbte-deck), [weather](https://github.com/nbte-online/nbte-weather)

Тулчейн (clang, lld) шукається в `nbte/c/.toolchain` або через `QNX_LLVM_BIN`.

## Застосунок у списку «Apps» замість власного рядка меню

My Vehicle лишається коротким: наші застосунки без природного місця відкриваються з одного списку — застосунку `Apps`.
Рецепт у шапці `nbte/c/nbte_apps.hpp`: застосунок експортує свій головний екран через `NBTE_OPEN_SCREEN(app, event)`,
його XML-вхід чіпляється до стокового головного меню (`applicationType="Custom" insertStateID="3"`), тож власного
рядка немає, а в `nbtapp.ini` стоять `title=...`, `apps_list=yes` і `requires=apps-menu`, і інсталер спершу ставить
`Apps`. `Apps` сам знаходить встановлені застосунки з `apps_list` (`nbte::listApps`): для нового застосунку в `Apps`
нічого не змінюється. Інший застосунок може відкрити будь-який через `nbte::openApp("Name")`. Так у списку стоять і
приклади SDK. Приклад і перевірки: [apps-menu](https://github.com/nbte-online/nbte-apps-menu). Перевірено лише в
емуляторі, на авто ще ні.

Застосунок, який має відкриватися і на блоці без `Apps` (так робить Themes), чіпляє вхід до меню застосунків
ConnectedDrive (`insertAfterFocusID="7514" insertStateID="50"`, іконка з `nbte.lineicon`), у функції старту викликає
`nbte::showEntryWithoutApps(app, 1)` (1 — id його `<entryButton>`) і називає `apps-menu` в `optional=`, а не в
`requires=`. Рядок видно, лише поки `Apps` не встановлено; це вирішується під час старту HMI.

## Вихідні файли

- [c/qnx-build.sh](../nbte/c/qnx-build.sh)
- [c/bmw_pluginapp.hpp](../nbte/c/bmw_pluginapp.hpp)
- [c/nbte_plugin.hpp](../nbte/c/nbte_plugin.hpp)
- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [c/nbte_power.h](../nbte/c/nbte_power.h): [темп у фоні](background-load.uk.md)

[Документація SDK за темами](README.uk.md)
