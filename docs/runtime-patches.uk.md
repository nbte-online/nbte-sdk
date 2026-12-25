# Виконання коду в потоці HMI та зміна плиток у пам’яті

[English](runtime-patches.md)

`PluginApp::post` може оновлювати моделі в потоці фреймворку. Створення там контролера віджета може
спричинити збій у `getHmiTimer`. Працюйте з об’єктами HMI в потоці HMI.

1. Зарезервуйте в XML вільний номер `focusEvent` з ціллю, якої немає серед станів.
2. Перед викликом події встановіть диспетчер. Він перехоплює `CFocusEvent::perform` для цієї цілі,
   а решту передає штатному методу. У процесі перехопленням може володіти лише один плагін.
3. Зніміть перехоплення перед вивантаженням. Перевірка збірки HmiMain3D через `/proc/self/as` відхиляє невідповідну
версію.

З [nbte_hmithread.hpp](../nbte/c/nbte_hmithread.hpp) для `<focusEvent id="65" target="64101" />`
і функції плагіна `onHmi`

```cpp
if (nbte::hmiThreadInstall(64101, &onHmi, log)) app->triggerEvent(65);
// During unload
nbte::hmiThreadRemove(log);
```

Для всіх віджетів плагінів `nbte::tileStatePatch` переспрямовує три виклики менеджера в оперативній пам’яті.
Вибір залишається в ConnectedDrive. Перезапуск HMI скидає зміну. Натискання обробляє штатний контролер,
доки не встановите `nbte::tileTapPatch` для підтримуваної плитки. Для штатної дії є `nbte::tileTapStock`.
Для одного віджета див. [Головний екран](home-screen.uk.md).

`nbte::findObjects` шукає вказівники на віртуальні таблиці в доступних для запису ділянках купи.
Скануйте один раз і перевіряйте `objectAlive` перед повторним використанням.
В емуляторі пошук триває 1,1-1,5 секунди, тому не запускайте його в потоці HMI. Пам’ять копіюється через
`/proc/self/as`: сторінку, яку за цей час звільнив інший потік, пошук пропускає, а пряме читання поклало б увесь HMI.

`nbte::scanMemory` — той самий обхід для власного пошуку: `visit.see(words, address)` отримує кожен шматок, `false`
зупиняє.

## Друк у текстове поле на екрані

[nbte_speller.hpp](../nbte/c/nbte_speller.hpp) передає літери з клавіатури чи телефону в штатне поле набору HMI:

```cpp
nbte::spellerInstall(log);                  // once; false on other firmware
nbte::spellerType("BMW 330d");              // any thread: UTF-8, '\b' deletes one character, '\f' all, '\n' is OK
nbte::controllerWake();                     // the HMI thread sleeps in its event queue
void idle(void*) { nbte::spellerRun(); }    // on the HMI thread: the idle function of controllerPatch
nbte::spellerRemove(log);                   // in the plugin's unload
```

Літери йдуть через ту саму функцію, що й від ручки, тож `action` і `resultAction` плагіна приходять як завжди. На ходу
HMI блокує свої поля, і заблоковане поле нічого не приймає й звідси. Не пишіть набране в лог. Перевірено в емуляторі
на `<input>` плагіна: латиниця, кирилиця, стирання, OK. Поля телефону й навігації мають той самий клас, але потребують
телефону чи карт, тож їх і набір номера ще треба спробувати в авто.

## Вихідні файли

- [c/nbte_hmithread.hpp](../nbte/c/nbte_hmithread.hpp)
- [c/nbte_firmware.hpp](../nbte/c/nbte_firmware.hpp)
- [c/nbte_tilestate.hpp](../nbte/c/nbte_tilestate.hpp)
- [c/nbte_hmiscan.hpp](../nbte/c/nbte_hmiscan.hpp)
- [c/nbte_speller.hpp](../nbte/c/nbte_speller.hpp)

[Документація SDK за темами](README.uk.md)
