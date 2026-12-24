# ClusterList

[English](README.md)

![ClusterList в емуляторі](screenshot.png)

![Список на приборці 6WB в емуляторі](cluster-frame.png)

Список усередині тахометра приборки 6WB, там, де з'являється штатний медіасписок.

У корені репозиторію виконайте `bash sdk/examples/clusterlist/build.sh`. Встановіть увесь каталог
`sdk/examples/clusterlist/build/ClusterList-package` під назвою `ClusterList` поруч з Apps. Залиште `hudsend` поруч із
плагіном.

Відкрийте **Apps → ClusterList**. **Next row** показує список і пересуває курсор, **Hide** повертає місце стрілкам.
Приборка малює три рядки, тому [плагін](src/clusterlist_app.cpp) надсилає три навколо поточного. Список лишається на
дисплеї й після завершення `hudsend`: перед виходом натисніть **Hide**.

- [nbte_kilist.h](../../nbte/c/nbte_kilist.h) перетворює тексти, курсор і вигляд на три аргументи для `hudsend`.
- [nbte_hudsend.hpp](../../nbte/c/nbte_hudsend.hpp) запускає `hudsend` і повідомляє про його завершення в потоці
  застосунку.

Приборка малює список лише на одному дисплеї: на проєкції, коли авто так закодоване і водій увімкнув для HUD
розважальний список, інакше в тахометрі. Перевірено в емуляторі на обох, на авто ще ні. Напис **finished** з'являється,
бо HmiMain3D сам прибирає дочірні процеси; він не доводить, що приборка щось намалювала.

Ті самі повідомлення з комп'ютера, у каталозі `sdk`:

```sh
python3 -c "from nbte import kilist; print(kilist.hudsend_command(kilist.window(['a', 'b', 'c'], 1)))"
```
