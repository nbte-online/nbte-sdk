# Вміст плитки зі штатним віджетом

[English](tiles-and-widgets.md)

C++-сторона: `nbte/c/nbte_pad.hpp` (`nbte::PadRow`) — один рядок клітинок у стоковий pad-віджет; рецепт і список
віджетів у шапці файлу, приклад — [weather](https://github.com/nbte-online/nbte-weather). Параметри віджетів
прошивки: `padspec/padspec.py` у [nbte-devtools](https://github.com/nbte-online/nbte-devtools).

1. У `apps/weather/res/Weather.xml` віджет `LT_Table_ID6L_Com_Pad_NoCall` для pad 950 задає `widgetName`.
   Генератор ігнорує `layoutType`.
2. Зіставте модель 96 (`raListModel`, `CustomMapping`) з параметрами віджета. Для початкових рядків потрібні
   наявні ідентифікатори TextDB. Невідомий ключ ламає віджет. Передайте один рядок у порядку стовпців.
   Кожному pad потрібні власні моделі.
3. Виберіть віджет в Options > Contents of main menu. Доти видно штатний вміст. Вибір за UUID зберігається
   після перезапуску HMI. Для [окремої картки](home-screen.uk.md) оголосіть pad у `nbtapp.ini`.

Перегляньте довгі назви з кореня робочого простору через `apps/weather/tools/tile_preview.py`.
Перевірте справжній вигляд через `tile_review.py` в емуляторі.

```bash
python3 apps/weather/tools/tile_preview.py names
```

- `nbte.tilesim`, `nbte.tilesim.preview` — `tilesim/tilesim.py draw WIDGET Param=...`
  ([nbte-devtools](https://github.com/nbte-online/nbte-devtools)); `preview.main(...)` для апки — Пререндер плитки
  головного меню на хості (близько 1 с, без емулятора): фон з реального кадру, шрифт HMI, виміряні розкладки 5
  стокових віджетів; аркуші станів апки з її шаблонів
- `nbte.png` — Мінімальний PNG-енкодер і crop, тільки stdlib
- `nbte.lineicon` — Іконки рядків меню у штатному стилі ID6 (білий контур, 48 px) для бази картинок застосунку і
  `<entryButton imageModel>`

## Вихідні файли

- [c/nbte_pad.hpp](../nbte/c/nbte_pad.hpp)
- [tilesim/__init__.py](../nbte/tilesim/__init__.py)
- [tilesim/preview.py](../nbte/tilesim/preview.py)
- [png.py](../nbte/png.py)
- [lineicon.py](../nbte/lineicon.py)

[Документація SDK за темами](README.uk.md)
