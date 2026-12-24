# Опис і відкриття екранів HMI

[English](hmi-states.md)

У [Minimal.xml](../examples/minimal/res/Minimal.xml) екрани описано в `hmiStates`.

1. Задайте заголовок `hmiState` 20 в `text`. Напис 41 читає модель 31. Кнопка 42 надсилає дію 21.
2. Спрямуйте `<focusEvent id="60" target="20" />` на стан 20. Експортуйте подію один раз поза просторами імен
   у [minimal_app.cpp](../examples/minimal/src/minimal_app.cpp).
3. З іншого плагіна в потоці HMI викличте `nbte::openApp("Minimal")` з назвою встановленої теки.
   Обробіть `false`, якщо застосунку чи експорту немає.

```cpp
NBTE_OPEN_SCREEN(nbte::app(), 60)
```

Подія, спрямована на дочірній стан (з `parentId`), нічого не робить і не лишає рядка в лозі, доки батьківський стан
хоч раз не показали після запуску HMI. Спершу відкрийте батьківський стан, а подію дочірнього надішліть, коли
батьківський уже на екрані. Стани прямо під головним станом застосунку відкриваються одразу.

З `sdk/` запустіть `nbte statepreview examples/minimal/res/Minimal.xml --state 20`.
Це наближення першого видимого фрагмента. Списки займають один умовний рядок. Динамічних моделей,
прокручування й графіки немає. Без додаткової графічної бібліотеки отримаєте текстову схему.

- `nbte_roll.hpp` — Штатний роликовий вибирач BMW (`editRoll` + `raRollModel`): колонки крутить контролер, результат
  після OK.
- `nbte_draw.h`, `nbte_draw.c` — Власне 2D-малювання + PNG-кодер. Без libc, без float.
- `nbte_ttf.h`, `nbte_ttf.c` — Текст TrueType на `NbteCanvas`: цілочисельний растеризатор, кеш гліфів. Шрифт
  читається з блоку під час роботи, у пакети не йде.
- `nbte_screen.h`, `nbte_screen.c` — Власне повноекранне вікно поверх HMI (рівень UI 3): усі кастомні інтерфейси
  малюються через нього. Лише QNX.

## Вихідні файли

- [c/nbte_apps.hpp](../nbte/c/nbte_apps.hpp)
- [statepreview.py](../nbte/statepreview.py)
- [c/nbte_roll.hpp](../nbte/c/nbte_roll.hpp)
- [c/nbte_draw.h](../nbte/c/nbte_draw.h)
- [c/nbte_ttf.h](../nbte/c/nbte_ttf.h)
- [c/nbte_screen.h](../nbte/c/nbte_screen.h)

[Документація SDK за темами](README.uk.md)
