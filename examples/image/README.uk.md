# Image

[English](README.md)

![Image in the emulator](screenshot.png)

Виконайте `bash build.sh` у цій теці, щоб створити `build/Image-package`.
Після встановлення відкрийте My Vehicle > Apps > Image.

Натисніть **Next step**. Біла стрілка зрушить на одну поділку, а синя дуга стане довшою.
Початкове значення — `0 / 8`. Після `8 / 8` наступне натискання поверне стрілку на нуль.

Застосунок реєструє обробник кнопки через `nbte::onAction`. За кожного натискання він заново малює
шкалу, стрілку й напис за допомогою `nbte_arc`, `nbte_needle` і `nbte_text`.
`nbte_png_encode` кодує малюнок у форматі PNG, а `nbte::showPng` виводить його на екран.

[Посібник SDK](../../README.md)
