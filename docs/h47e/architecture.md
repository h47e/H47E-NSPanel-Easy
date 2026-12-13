# H47E NSPanel Easy — Architecture

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md)

## Обзор системы

```mermaid
flowchart TD
    HA["Home Assistant"]
    BP["H47E Blueprint"]
    MON["Performance Monitor"]
    BATCH["Batch API"]
    LEGACY["Legacy API"]
    ESP["ESPHome / ESP32"]
    TFT["Nextion TFT"]
    HW["Hardware buttons and relays"]

    HA <--> BP
    BP --> BATCH
    BP --> LEGACY
    BATCH --> ESP
    LEGACY --> ESP
    ESP --> HA
    ESP <--> TFT
    ESP <--> HW
    HA --> MON
```

## Компоненты

### Home Assistant

Хранит состояния устройств и параметры автоматизации.

Предоставляет сущности освещения, климата,
датчиков и других устройств умного дома.

Обрабатывает действия пользователя.

### Blueprint

Формирует конфигурацию NSPanel.

Обрабатывает события панели.
Назначает устройства и пользовательские действия.

Определяет содержимое страниц, цветов и иконок.

Выбирает пакетный или резервный алгоритм.

### ESPHome

Обеспечивает связь ESP32 с Home Assistant.

Принимает команды API.
Обрабатывает подписки на состояния устройств.

Управляет дисплеем и физическими кнопками.

Предоставляет диагностические датчики.

### Nextion TFT

Содержит пользовательский интерфейс панели.

Отображает страницы, значения и иконки.

Передаёт события сенсорного экрана в ESP32.

### Performance Monitor

Отдельная карточка Home Assistant.

Используется для наблюдения за производительностью,
профилирования инициализации и диагностики ESP32.

Не требуется для обычного управления панелью.

## Инициализация

```mermaid
sequenceDiagram
    participant HA as Home Assistant
    participant BP as Blueprint
    participant ESP as ESP32
    participant TFT as Nextion

    HA->>BP: Initialization request
    BP->>ESP: Version and configuration
    BP->>ESP: Subscription batches
    BP->>ESP: Button configuration
    BP->>ESP: Home controls
    BP->>ESP: Appearance settings
    BP->>ESP: Remaining settings
    ESP->>TFT: Display component updates
    ESP-->>HA: Panel events
```

Диаграмма показывает основные этапы инициализации.

Она не является полным перечнем API-вызовов
и не описывает точный порядок всех команд.

## Пакетный API

Несколько настроек объединяются в один вызов API.

Основные пакетные методы:

| Method | Purpose |
| --- | --- |
| api_subscribe_batch | Подписки на сущности |
| buttons_setup_batch | Настройка страниц кнопок |
| component_val_batch | Числовые значения |
| component_color_batch | Цвета компонентов |
| component_text_batch | Текст и символы |
| component_batch | Смешанные команды |

Каждый метод имеет собственные ограничения.

Объединять произвольные команды без проверки
возможностей обработчика ESPHome нельзя.

## Резервный алгоритм

```mermaid
flowchart TD
    A["Prepare settings"]
    B{"Batch enabled?"}
    C{"Payload supported?"}
    D["Send batch"]
    E["Send legacy commands"]

    A --> B
    B -- Yes --> C
    B -- No --> E
    C -- Yes --> D
    C -- No --> E
```

Конкретные условия зависят от пакетного метода.

Резервные ветки позволяют использовать
отдельные вызовы вместо пакетных команд.

Это не означает автоматического повторения команды
при любой ошибке транспорта или прошивки.

## Home controls

Blueprint 9.3.5 объединяет шесть настроек:

- climate_chip_visibility
- chip_font
- chip_calendar_lead
- custom_buttons_font
- unavailable_behavior
- custom_buttons_confirm

В пакетном режиме используется один вызов API.

Резервный алгоритм сохраняет шесть отдельных вызовов
с прежним порядком передачи настроек.

Постоянные тесты сравнивают оба алгоритма.

## Home appearance

Настройки внешнего вида главного экрана
сначала собираются во временную структуру.

Затем формируются отдельные пакеты
для цветов и текстовых символов.

Пакетный путь поддерживает до восьми цветов
и до четырёх иконок этого блока.

Перед отправкой проверяются размеры пакетов,
диапазоны RGB и допустимые страницы.

При неподходящих данных используется
сохранённый резервный алгоритм.

## Подписки на состояния устройств

Подписки уменьшают необходимость дополнительных
обращений к Blueprint при обновлении состояний.

В проверенной конфигурации используется
72 подписки, передаваемые девятью пакетами.

Количество зависит от настроек конкретной панели.

## Независимое обновление компонентов

| Component | Update action |
| --- | --- |
| Blueprint | Замена файла и перезагрузка автоматизаций |
| ESPHome | Сборка и установка прошивки |
| Nextion TFT | Обновление дисплея |
| Performance Monitor | Обновление карточки |
| Documentation | Обновление панели не требуется |

Совместимость компонентов проверяется до установки.

Одинаковые отображаемые номера версий
не гарантируют одинаковый исходный код прошивки.

## Контроль качества

H47E Blueprint CI проверяет:

- YAML lint.
- Лимит уникальных шаблонов.
- Формирование пакетов API.
- Эквивалентность Home controls.
- Формирование цветов и иконок.
- Условия выбора резервных веток.

Тесты выполняются отдельно от Home Assistant.

Физические испытания остаются обязательными
перед выпуском стабильной версии.

## Связанные материалы

- [Batch API](api.md)

- [Performance](performance.md)
- [Recovery](recovery.md)
- [Upstream documentation](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.upstream.md)
- [Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)
