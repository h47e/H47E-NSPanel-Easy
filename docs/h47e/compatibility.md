# H47E NSPanel Easy — Compatibility

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md) |
[Установка](installation.md) |
[Batch API](api.md)

## Проверенная конфигурация

| Component | Version or configuration |
| --- | --- |
| Hardware | SONOFF NSPanel EU |
| MCU | ESP32 |
| Display | Nextion 480 × 320 |
| Framework | ESP-IDF |
| Blueprint | H47E 9.3.5 |
| Reported firmware version | 2026.12.0 |
| Reported TFT version | 2026.12.0 |
| Performance Monitor | 1.8.1 |
| Local test environment | Python 3.12 |
| GitHub Actions environment | Python 3.11 |

Дата испытаний: 12 декабря 2026 года.

Номер версии прошивки отображается в диагностике.

Он не гарантирует идентичность исходного кода
оригинальной прошивке NSPanel Easy.

## Аппаратная совместимость

| Device | Status |
| --- | --- |
| SONOFF NSPanel EU | Tested |
| SONOFF NSPanel US | Not validated |
| SONOFF NSPanel Pro | Unsupported |
| Other Nextion devices | Not validated |

Модифицированный TFT предназначен для NSPanel EU.

Не устанавливайте его на другие модели
без проверки аппаратной совместимости.

## Совместимость компонентов

| Configuration | Status |
| --- | --- |
| H47E Blueprint 9.3.5 + tested H47E firmware | Tested |
| H47E Blueprint 9.3.5 + tested H47E TFT | Tested |
| H47E Blueprint 9.3.5 + Monitor 1.8.1 | Tested |
| H47E Blueprint 9.3.5 + original firmware | Not validated |
| H47E Blueprint 9.3.5 + original TFT | Not validated |
| H47E Blueprint 9.3.5 + older H47E firmware | Depends on API |

Поддержка резервных алгоритмов не гарантирует
совместимость со всеми предыдущими прошивками.

## Необходимые пакетные методы

| Method | Purpose |
| --- | --- |
| api_subscribe_batch | Entity subscriptions |
| api_subscribe_end | Subscription finalization |
| buttons_setup_batch | Button pages |
| component_val_batch | Numeric settings |
| component_color_batch | Color settings |
| component_text_batch | Text and icons |
| component_batch | Mixed memory settings |

Наличие методов можно проверить
в инструментах разработчика Home Assistant.

Проверка наличия действия не требует его выполнения.

Состав параметров описан в документе [Batch API](api.md).

Исходный код обработчиков проверен
в коммите прошивки d9b211fd.

## Home Assistant

Blueprint использует автоматизации Home Assistant
и шаблоны Jinja.

Постоянные тесты моделируют необходимые
функции шаблонов.

Минимальная поддерживаемая версия Home Assistant
для Blueprint 9.3.5 отдельно не установлена.

Не следует считать прохождение тестов Python
подтверждением совместимости со всеми версиями HA.

## ESPHome Device Builder

Версия Device Builder отличается
от отображаемой версии прошивки NSPanel Easy.

Обновление Device Builder само по себе
не требует перепрошивки работающей панели.

Совместимость новой версии необходимо проверять
при следующей сборке прошивки.

## Результаты испытаний

| Test | Result |
| --- | --- |
| Initialization benchmark | 20 successful runs |
| Page transition RTT | 100 successful transitions |
| H47E regression tests | 22 passed |
| YAML lint | Passed |
| Distinct template budget | 700/700 |
| GitHub Actions | Passed |
| ESP32 memory snapshot | No observed regression |

Полные результаты:

[Performance](performance.md)

## Незавершённые проверки

- Длительное наблюдение за памятью ESP32.
- Полная проверка физического интерфейса.
- Светлая тема.
- Восстановление после перезапуска Home Assistant.
- Восстановление из резервной копии.
- Установка на чистое устройство.
- Совместимость с NSPanel US.
- Другие комбинации версий компонентов.

## Правила обновления

Обновляйте компоненты независимо.

Сохраняйте проверенные версии и резервные копии.

При сравнении производительности не меняйте
одновременно прошивку, TFT и Blueprint.

Перед стабильным выпуском повторите
функциональные испытания физической панели.
