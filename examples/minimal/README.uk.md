# Minimal

[English](README.md)

![Minimal in the emulator](screenshot.png)

Виконайте `bash build.sh` у цій теці, щоб створити `build/Minimal-package`.
Після встановлення відкрийте My Vehicle > Apps > Minimal.

Спочатку на екрані видно `Hello from Minimal`. Двічі натисніть **Press me**.
Після першого натискання з’явиться `Pressed 1 time`, після другого — `Pressed 2 times`.

Через `nbte::onAction` застосунок реєструє обробник натискань. Він збільшує лічильник,
оновлює напис через `updateModel` і записує кількість натискань у журнал через `nbte::log`.

[Посібник SDK](../../README.md)
