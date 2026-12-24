# Навігація та медіа на HUD і панелі приладів

[English](hud-and-cluster.md)

Модулі для авто — це чиста логіка, без I/O. Їх можна використовувати і на ПК, і в інсталері.

Виберіть ціль, сформуйте команду на комп’ютері й скористайтеся нативною програмою на головному блоці.
Приклад із [nbte/nav.py](../nbte/nav.py). `both` вибирає панель 6WB і HUD. Вибирайте `6wa` окремо.

На блоці повідомлення відправляє [hudsend](../native/hudsend). Це DSI-клієнт `DSYSMOSTServer`, він сам чекає на
ResultAck і повертає код виходу 0 / 1 / 2 / 3.

```bash
python3 -m nbte.nav hudsend right 150 m both
python3 -m nbte.nav hudsend-hide 6wa
```

Перша команда виводить рядок, що починається з `hudsend 0:220:0020`.
Друга виводить `hudsend 0:204:000100`.

- **Приборка і HUD** — Свої підказки навігації (стрілка + відстань) на 6WB, HUD 6WB і 6WA; малює сама прошивка
  приборки через MOST HUDTerminal — `nbte.hudterm`, `nbte.nav`, [hudsend](../native/hudsend),
  [playnav](https://github.com/nbte-online/nbte-playnav)
- `nbte.iap2` — iAP2 route guidance (CarPlay): розбір потоку телефона у підказки для `nbte.nav`; синтетична поїздка
  для тестів; C-двійник у [playnav](https://github.com/nbte-online/nbte-playnav), таблиці для нього —
  `python3 -m nbte.nav c-header`
- `nbte.hudterm` — Протокол HUDTerminal (FBlock 0x82): інстанси, коди операцій і функцій, формат аргументів
  [hudsend](../native/hudsend) (`INST:FKT[:OP]:HEX`)
- `nbte.kilist` — Список на приборці 6WB всередині тахометра (MOST FBlock 0xCA KIList): `window` (3 рядки + курсор),
  `title` (два рядки тексту), `off`; перевірено в емуляторі; для C є [nbte_kilist.h](../nbte/c/nbte_kilist.h),
  приклад [clusterlist](../examples/clusterlist/README.uk.md); [playnav](https://github.com/nbte-online/nbte-playnav)
  показує там свій медіасписок
- `nbte.nav` — Підказки навігації: стрілки, профілі 6WB / 6WB-HUD / 6WA, послідовності show/hide. CLI: `dump`,
  `hudsend`, `hudsend-hide`

## Вихідні файли

- [nav.py](../nbte/nav.py)
- [hudterm.py](../nbte/hudterm.py)
- [iap2.py](../nbte/iap2.py)
- [kilist.py](../nbte/kilist.py)
- [nbte_kilist.h](../nbte/c/nbte_kilist.h)
- [nbte_hudsend.hpp](../nbte/c/nbte_hudsend.hpp): запуск hudsend із плагіна HMI

[Документація SDK за темами](README.uk.md)
