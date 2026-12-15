# List

[English](README.md)

![List in the emulator](screenshot.png)

Виконайте `bash build.sh` у цій теці, щоб створити `build/List-package`.
Після встановлення відкрийте My Vehicle > Apps > List.

Виберіть **Item 3** у списку з восьми рядків. Замість `Pick an item` з’явиться `Picked: Item 3`.
Посуньте повзунок **Slider**. Напис `Slider: 50` покаже нове значення від 0 до 100.

Під час запуску застосунок заповнює список через `updateModel`. Обробник, який реєструє
`addHandlerWithMap`, отримує індекс рядка. Через `nbte::onAction` застосунок відстежує натискання
й рух повзунка, а через `readInt32` зчитує його значення.

[Посібник SDK](../../README.md)
