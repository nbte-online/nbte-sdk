# Attention

[English](README.md)

![Екран Attention в емуляторі](screenshot.png)

![Список Apps зі значком Attention](apps-badge.png)

Запусти тут `bash build.sh`, щоб створити `build/Attention-package`.
Після встановлення відкрий My Vehicle > Apps > Attention.

Якщо лічильник на нулі, двічі натисни **Add an action**. З’явиться напис `Waiting: 2 (Example action)`.
Кнопка викликає `nbte_attention_set` і збільшує лічильник на один (до 99). **Clear** викликає
`nbte_attention_clear` і скидає лічильник до `Waiting: 0`. **Refresh** лише перечитує дані.
Коли екран відкривається та після кожного натискання плагін оновлює напис через `nbte_attention_read`.

Список Apps і його плитка на головному екрані підсумовують лічильники з файлів установлених застосунків.
Цей приклад записує дані у `/var/opt/nbte/attention/Attention.txt`. Плитка також враховує оновлення,
які знайшов Deck, тому після скидання Attention сума може бути більшою за нуль.
Див. [посібник SDK](../../README.uk.md).
