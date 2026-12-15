# Tile

[English](README.md)

![Tile in the emulator](screenshot.png)

Виконайте `bash build.sh` у цій теці, щоб створити `build/Tile-package`.
Після встановлення відкрийте My Vehicle > Apps > Tile.

На головному екрані виберіть **Options > Contents of main menu > Tile (SDK example)**.
Торкніться плитки, щоб відкрити той самий екран, що й через Apps. Щоразу, коли ви відкриваєте екран,
число після `Opened:` збільшується на одиницю і на плитці, і на екрані.

Через `nbte::onScreen` плагін відстежує появу екрана. Він оновлює плитку через `nbte::PadRow::show`,
а напис на екрані — через `updateModel`.

[Посібник SDK](../../README.md)
