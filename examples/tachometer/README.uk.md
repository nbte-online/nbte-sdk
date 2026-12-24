# Tachometer

[English](README.md)

![Tachometer в емуляторі з тестовими значеннями](screenshot.png)

Вебзастосунок: оберти, передача, швидкість і запас ходу на сторінці, без плагіна й компілятора. Кнопка показує
швидкість і передачу списком на приборці або проєкції.

```sh
nbte web serve sdk/examples/tachometer/Tachometer      # на цьому комп'ютері, дані авто вигадані
nbte web pack sdk/examples/tachometer/Tachometer       # Tachometer.nbtpkg
devtools/nbtdev/nbt_dev.py deploy Tachometer --from sdk/examples/tachometer/Tachometer --hot      # емулятор
```

Відкрийте **Apps → Tachometer**; має стояти Browser з рушієм. Посібник: [вебзастосунки](../../docs/web-apps.uk.md).

Перевірено в емуляторі: відкриття з Apps, контролер, список на HUD, який зникає після виходу. Емулятор не надсилає
змінних обертів і швидкості, тому на знімку значення, записані вручну. На авто ще не запускали.
