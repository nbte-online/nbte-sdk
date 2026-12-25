# Дані авто й обмін повідомленнями через nbus

[English](car-data.md)

Один плагін слухає Car Data Service. Читайте останні дані з оперативної пам’яті через `nbte_gps_read()`
і `nbte_drive_read()`. Перед використанням координат перевірте `fix`. Режим -1 означає, що даних ще немає.
Назви режимів відповідають нумерації панелі приладів, яку ще не перевірили на авто.
Не записуйте в журнал і не передавайте точних координат.

Після успішного читання Weather округлює координати до сотих у `apps/weather/src/weatherd.c`.

```c
*lat = nbte_gps_round(car.lat_e6, 2);
*lon = nbte_gps_round(car.lon_e6, 2);
```

- `nbte_gps.h`, `nbte_gps_cds.hpp` — GPS-позиція авто в RAM (`/dev/shmem/nbte/gps`): один плагін публікує, читає
  будь-який застосунок (з містом із карти).
- `nbte_drive.h`, `nbte_drive_cds.hpp` — Режим руху (COMFORT / SPORT / ECO PRO) у RAM (`/dev/shmem/nbte/drive`), той
  самий підхід.
- `nbte_vehicle.h`, `nbte_vehicle_cds.hpp` — Пальне, запас ходу й пробіг у RAM (`/dev/shmem/nbte/vehicle`), той самий
  підхід. Пробіг (`driving.odometer`) ще не перевірено в машині: емулятор його не надсилає.
- **Дані авто** — 6WB PDU-слоти (годинник, одометр, температура, передача), 236 вхідних повідомлень приборки,
  GPS-позиція з HU, OBD через шлюз (тільки читання) — [rcbridge](https://github.com/nbte-online/nbte-rcbridge) (OBD
  через шлюз), [rcdash](https://github.com/nbte-online/nbte-rcdash) (дані RaceChrono на плитці),
  [weather](https://github.com/nbte-online/nbte-weather) (GPS-позиція з HU)
- **Інтернет** — en5 (ASIX USB-Ethernet), BT PAN з телефону (PANU), перевірка мережі в NetLink —
  [netlink](https://github.com/nbte-online/nbte-netlink)
- `nbte.bus` — **nbus** — єдиний контракт, яким наші модулі говорять між собою. Framing — чиста логіка, сокети/файли
  — тонкий I/O

SDK не описує окремого формату даних RCBridge. Далі наведено контракт nbus.

## nbus — зв'язок між модулями

`nbte.bus` (Python) + `nbte/c/nbte_bus.hpp` (C/C++) — один дротовий кадр для обох сторін: 4 байти BE-довжини, далі
JSON `{"m":method,"a":args}` (запит) / `{"ok":true,"r":...}` або `{"ok":false,"e":...}` (відповідь). Два патерни:

- **call** (request/response) — короткоживуче TCP-з'єднання на `127.0.0.1:<port>`, один запит → одна
  відповідь. `bus.call(port, method, args)` ↔ `bus.serve(handlers)`; у C — `nbus_call(...)`. Для команд між процесами.
- **state** зберігає останнє значення. Видавець атомарно перезаписує файл з одним кадром через один
  `write()` і `ftruncate`. У `/dev/shmem` на QNX 6.5 немає `rename()`. Споживачі читають поточний стан.
  Пара `bus.publish_state` і `read_state` відповідає `nbus_state_write` і `nbus_state_read`.

```bash
python3 -m unittest discover -s tests            # includes the bus tests (framing, loopback call, state, capabilities)
python3 -m unittest tests.test_nbus_interop      # C client <-> Python server, the same wire format
python3 -m nbte.bus echo-serve 50055 &           # manual check: a ping/echo endpoint
python3 -m nbte.bus call 50055 echo '{"x":1}'
```

### Можливості (capabilities): залежності між модулями

Хто кому потрібен, кожен застосунок пише в `res/nbtapp.ini` (`provides=` / `requires=` / `optional=`, назви можливостей
через кому). Інсталер за цими полями ставить залежності й попереджає перед видаленням. nbus дає те
саме під час роботи, і правило тут одне: **назва можливості = адреса в nbus**.

- Провайдер щоцикла публікує state-файл `/dev/shmem/nbte/<можливість>`: `bus.provide(cap, args)` ↔
  `nbus_provide(cap, json)`.
  Поле `"ts"` додається саме.
- Споживач читає: `bus.use(cap)` ↔ `nbus_use(cap, ...)`. Отримав `None` / від'ємний код (провайдера немає, він ще
  не опублікував або його значення старше за 120 с) — **деградує**: працює без цього або робить роботу сам. Так виходить
  опціональна залежність без падінь.
- `NBTE_CAPS` перевизначає теку (тести, емулятор). Ручна перевірка: `python3 -m nbte.bus use internet`.

Живий приклад — `internet`. Інтернет потрібен не всім, але хто пише `requires=internet` або `optional=internet`,
отримує до нього доступ: NetLink (`provides=internet`) знаходить io-pkt стек, через який зараз є інтернет, і публікує
`{"online","stack","dns","local_ip","public_ip","ts"}`. Weather бере цей стек через `nbus_internet_stack()` (стек
`default` → без `SOCK`). Без NetLink Weather у мережу не ходить і показує «No internet (NetLink)». Інсталер для
`requires=internet` ставить
NetLink як залежність і окремо показує «потрібно на місці: інтернет у блоці».

## Вихідні файли

- [c/nbte_gps.h](../nbte/c/nbte_gps.h)
- [c/nbte_gps_cds.hpp](../nbte/c/nbte_gps_cds.hpp)
- [c/nbte_drive.h](../nbte/c/nbte_drive.h)
- [c/nbte_drive_cds.hpp](../nbte/c/nbte_drive_cds.hpp)
- [c/nbte_vehicle.h](../nbte/c/nbte_vehicle.h)
- [c/nbte_vehicle_cds.hpp](../nbte/c/nbte_vehicle_cds.hpp)
- [bus.py](../nbte/bus.py)
- [c/nbte_bus.hpp](../nbte/c/nbte_bus.hpp)

[Документація SDK за темами](README.uk.md)
