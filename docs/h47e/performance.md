# H47E NSPanel Easy — Performance

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md)

## Цели оптимизации

- Сокращение количества вызовов ESPHome API.
- Ускорение передачи настроек панели.
- Сохранение функциональности.
- Сохранение резервных алгоритмов.
- Контроль количества шаблонов Jinja.
- Стабильное потребление памяти ESP32.

## История оптимизации

| Blueprint | API calls | Mean init, ms | Mean transfer, ms |
| --- | ---: | ---: | ---: |
| Original profile | 157 | — | — |
| 9.3.2 | 55 | 644.93 | 558.76 |
| 9.3.3 | 54 | 567.68 | 480.80 |
| 9.3.4 | 48 | 496.24 | 418.46 |
| 9.3.5 | 47 | 496.90 | 413.89 |

Сокращение количества вызовов API относительно
исходного профиля составляет 70,06%.

Среднее время инициализации относительно
Blueprint 9.3.2 сократилось на 22,95%.

Версия 9.3.5 сокращает количество вызовов API,
но не показывает заметного ускорения полной
инициализации относительно версии 9.3.4.

## Результаты Blueprint 9.3.5

Дата испытаний: 12 декабря 2026 года.

| Metric | Result |
| --- | ---: |
| Successful initialization runs | 20/20 |
| Failed runs | 0 |
| API calls | 47 |
| Entity subscriptions | 72 |
| Subscription batches | 9 |
| Mean initialization | 496.896 ms |
| Median initialization | 492.562 ms |
| Minimum initialization | 437.744 ms |
| Maximum initialization | 572.548 ms |
| P95 initialization | 560.206 ms |
| Mean startup | 83.010 ms |
| Mean settings transfer | 413.886 ms |
| Mean trace duration | 423.050 ms |

## Распределение времени

```mermaid
flowchart TD
    A["Initialization request"]
    B["Startup: 83.01 ms"]
    C["Settings transfer: 413.89 ms"]
    D["Total: 496.90 ms"]
    A --> B --> C --> D
```

Startup — интервал между запросом инициализации
и первым вызовом передачи настроек.

Settings transfer — интервал передачи настроек,
измеряемый Performance Monitor.

Trace duration — время выполнения автоматизации
по данным Home Assistant Trace.

Эти показатели относятся к разным этапам измерения.
Их нельзя считать временем отрисовки дисплея.

## Методика испытаний

Используется NSPanel Performance Monitor 1.8.1.

### Initialization benchmark

1. Установить проверяемую версию Blueprint.
2. Перезагрузить автоматизации Home Assistant.
3. Открыть Performance Monitor.
4. Выполнить одиночную инициализацию.
5. Проверить количество вызовов API.
6. Запустить серию из 20 инициализаций.
7. Установить паузу между тестами 3000 мс.
8. Экспортировать результаты в JSON.

При сравнении версий необходимо сохранять
одинаковые настройки панели и состав сущностей.

Не следует одновременно обновлять Blueprint,
прошивку ESPHome и TFT.

### RTT benchmark

Используются 20 циклов переходов между страницами.

Маршрут тестирования:

```text
home_simple
  -> entitypage01
  -> entitypage02
  -> weather01
  -> buttonpage04
  -> home_simple
```

Один цикл содержит пять измерений.
Полная серия содержит 100 измерений.

RTT характеризует измеряемый монитором обмен
командами и событиями при смене страницы.

RTT не является прямым измерением времени
реакции сенсорного экрана на касание.

## Состояние ESP32

Показатели после испытаний Blueprint 9.3.5:

| Metric | Result |
| --- | ---: |
| Free heap | 218.5 KiB |
| Largest free block | 108 KiB |
| Current loop time | 18 ms |
| Wi-Fi RSSI | -36 dBm |
| Uptime | 23 h 27 min |
| Historical minimum free heap | 215.1 KiB |
| Historical maximum free heap | 220.0 KiB |

История памяти не показывает постоянного снижения.

Суточная история также содержит отдельные скачки
времени цикла и падения уровня сигнала Wi-Fi.

История охватывает несколько версий Blueprint.
Причины отдельных скачков пока не установлены.

Эти измерения не заменяют длительные испытания
на утечки памяти.

## Метрики Blueprint

| Metric | Result |
| --- | ---: |
| File size | 957406 bytes |
| Lines | 14447 |
| Blueprint inputs | 707 |
| Expanded automation size | 589869 chars |
| Jinja template occurrences | 1498 |
| Distinct Jinja templates | 700 |
| Boot init template occurrences | 366 |
| Boot init distinct templates | 215 |
| Boot init expanded size | 103026 chars |
| YAML lint violations | 0 |
| H47E regression test methods | 22 |

Лимит 700 уникальных шаблонов установлен в CI.

Он не является системным ограничением Home Assistant.

## Воспроизводимость

Проверенный коммит Blueprint:

```text
0107d0f2820cecf85814d2453e9ac613d104a1c9
```

SHA-256 файла Blueprint:

```text
8e3e70f73f9dcd5ef4d69d3d844c0500e18e5d86a3cb29b3354d887de3964b3d
```

[Исходный коммит](https://github.com/h47e/H47E-NSPanel-Easy/commit/0107d0f2820cecf85814d2453e9ac613d104a1c9)

[Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)

## Ограничения

Результаты получены на одной физической NSPanel EU.

Производительность зависит от конфигурации Home Assistant,
количества сущностей, состояния сети и нагрузки сервера.

Показатели не являются гарантированными
характеристиками всех установок NSPanel.

Исходные диагностические JSON могут содержать
личные данные, имена устройств и координаты.

Для публичной документации используются
только обезличенные результаты.

## Релизная упаковка

Результаты испытаний относятся к исходному коммиту.

При подготовке h47e-v9.3.5-rc.1 изменён только source_url
в файле Blueprint.

SHA-256 релизного Blueprint:

```text
e6a305f9b23d47ce45af34bb82cca0c9bf49aeef4546bc86ccd527ea27e421b3
```

Исходная контрольная сумма испытаний сохранена.
