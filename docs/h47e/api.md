# H47E NSPanel Easy — Batch API

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md) |
[Архитектура](architecture.md) |
[Производительность](performance.md)

## Обзор

Пакетный API позволяет передавать несколько настроек
панели одним вызовом ESPHome.

Поддержка пакетных методов зависит от версии прошивки.

Документация составлена по исходному коду
прошивки H47E, коммит `d9b211fd`.

Проверенная версия Blueprint: 9.3.5.

## Список методов

| Method | Maximum entries | Text byte limit |
| --- | ---: | ---: |
| component_val_batch | 8 | — |
| component_color_batch | 8 | — |
| component_text_batch | 8 | 4096 |
| component_batch | 8 | 4096 |
| api_subscribe_batch | 8 | — |
| api_subscribe_end | End marker | — |
| buttons_setup_batch | 4 pages | 8192 |

Прочерк означает отсутствие отдельного ограничения
в рассматриваемом обработчике.

Другие ограничения ESPHome и прошивки сохраняются.

## Имена действий

Действия ESPHome доступны в Home Assistant
с префиксом имени устройства.

В примерах используется условное имя `example_panel`.

Замените его именем своей панели.

Примеры изменяют настройки устройства.
Не выполняйте их на рабочей панели без необходимости.

## component_val_batch

Передача числовых значений компонентов.

### Parameters (component_val_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| pages | string[] | Target pages |
| ids | string[] | Component identifiers |
| values | int[] | Component values |

### Constraints (component_val_batch)

- От одного до восьми компонентов.
- Все массивы имеют одинаковую длину.
- Идентификаторы компонентов не могут быть пустыми.
- Значения передаются как int32.

### Example (component_val_batch)

```yaml
action: esphome.example_panel_component_val_batch
data:
  pages: [mem, mem]
  ids: [chip_font, custom_buttons_font]
  values: [8, 8]
```

Резервный метод: `component_val`.

### Home controls

Blueprint 9.3.5 использует этот метод
для передачи шести настроек одним пакетом.

| Position | Component |
| ---: | --- |
| 1 | climate_chip_visibility |
| 2 | chip_font |
| 3 | chip_calendar_lead |
| 4 | custom_buttons_font |
| 5 | unavailable_behavior |
| 6 | custom_buttons_confirm |

Параметр `chip_calendar_lead` содержит минуты.

Параметр `custom_buttons_confirm` содержит битовую маску
семи пользовательских кнопок.

Допустимые значения этой маски: 0–127.

Постоянные тесты H47E проверяют все 128 комбинаций.

## component_color_batch

Передача цветов компонентов.

### Parameters (component_color_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| pages | string[] | Target pages |
| ids | string[] | Component identifiers |
| colors | int[] | Flattened RGB values |

### Constraints (component_color_batch)

- От одного до восьми компонентов.
- Количество страниц равно количеству компонентов.
- На каждый компонент приходится три числа RGB.
- Каждый канал RGB находится в диапазоне 0–255.
- Идентификаторы не могут быть пустыми.

### Example (component_color_batch)

```yaml
action: esphome.example_panel_component_color_batch
data:
  pages: [home, home]
  ids: [value01, value01_icon]
  colors:
    - 237
    - 243
    - 248
    - 107
    - 223
    - 197
```

Первый цвет относится к `value01`.

Второй цвет относится к `value01_icon`.

Прошивка преобразует RGB в формат RGB565.

Резервный метод: `component_color`.

## component_text_batch

Передача текстовых значений и символов.

### Parameters (component_text_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| pages | string[] | Target pages |
| ids | string[] | Component identifiers |
| lengths | int[] | Number of strings per component |
| texts | string[] | Flattened text values |

### Constraints (component_text_batch)

- От одного до восьми компонентов.
- Не более 64 строк текста в пакете.
- Общий размер текста не превышает 4096 байт.
- Каждая длина находится в диапазоне 1–64.
- Сумма lengths равна количеству элементов texts.
- Идентификаторы не могут быть пустыми.

Для страницы `mem` запрещены следующие компоненты:

- command
- details_overlap

Для них сохраняются специальные способы обработки.

### Example (component_text_batch)

```yaml
action: esphome.example_panel_component_text_batch
data:
  pages: [mem, mem]
  ids: [date_format, time_format]
  lengths: [1, 1]
  texts: ["%d.%m.%Y", "%H:%M"]
```

Пакет передаёт два формата отображения даты и времени.

Резервный метод: `component_text_list`.

## component_batch

Смешанный пакет настроек страницы `mem`.

Этот метод принимает цвета, числа и текст
в одном вызове API.

### Parameters (component_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| ids | string[] | Component identifiers |
| kinds | string[] | Operation types |
| numbers | int[] | Flattened numeric values |
| texts | string[] | Text values |

### Operation types

| Kind | Numbers consumed | Texts consumed |
| --- | ---: | ---: |
| color | 3 | 0 |
| value | 1 | 0 |
| text | 0 | 1 |

### Constraints (component_batch)

- От одной до восьми операций.
- Длина ids равна длине kinds.
- Максимум 24 числовых значения.
- Максимум восемь текстовых значений.
- Максимум 4096 байт текста.
- RGB находится в диапазоне 0–255.
- Числовые операции принимают только 0 или 1.
- Все переданные значения должны быть использованы.

Параметр pages отсутствует.
Обработчик использует страницу `mem`.

### Supported color components

- date_color
- time_color
- button_left_label_color
- button_right_label_color
- relay1_icon_color
- relay2_icon_color
- button_bar_color_on
- button_bar_color_off

### Supported numeric components

- button_left
- button_right

### Supported text components

- date_format
- time_format
- button_left_label
- button_right_label
- relay1_icon
- relay2_icon

### Example (component_batch)

```yaml
action: esphome.example_panel_component_batch
data:
  ids:
    - date_color
    - time_color
    - date_format
    - time_format
  kinds:
    - color
    - color
    - text
    - text
  numbers:
    - 237
    - 243
    - 248
    - 107
    - 223
    - 197
  texts:
    - "%d.%m.%Y"
    - "%H:%M"
```

Обработчик проверяет весь пакет перед выполнением.

Произвольные компоненты не поддерживаются.

Расширение списка разрешённых компонентов
требует изменения прошивки ESPHome.

## api_subscribe_batch

Пакетная регистрация подписок на сущности.

### Parameters (api_subscribe_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| push_id | string | Subscription push identifier |
| binding_text | string[] | Flattened text fields |
| binding_values | int[] | Flattened numeric fields |

Каждая подписка содержит восемь строковых полей.

| Position | Field |
| ---: | --- |
| 1 | page |
| 2 | component |
| 3 | entity |
| 4 | device_class |
| 5 | attribute |
| 6 | icon_on |
| 7 | icon_off |
| 8 | icon_name |

Каждая подписка содержит семь числовых полей.

| Position | Field |
| ---: | --- |
| 1 | Active color R |
| 2 | Active color G |
| 3 | Active color B |
| 4 | Inactive color R |
| 5 | Inactive color G |
| 6 | Inactive color B |
| 7 | Inverted flag |

### Constraints (api_subscribe_batch)

- От одной до восьми подписок.
- push_id не может быть пустым.
- Длина binding_text кратна восьми.
- Длина binding_values равна числу подписок × 7.
- Page, component и entity не могут быть пустыми.
- RGB находится в диапазоне 0–255.
- Inverted flag принимает только 0 или 1.

Все пакеты одной регистрации используют
одинаковый push_id.

### Example (api_subscribe_batch)

Условный пакет с одной подпиской:

```yaml
action: esphome.example_panel_api_subscribe_batch
data:
  push_id: "example-push"
  binding_text:
    - home
    - value01
    - sensor.example_temperature
    - temperature
    - ""
    - ""
    - ""
    - "mdi:thermometer"
  binding_values:
    - 107
    - 223
    - 197
    - 65
    - 75
    - 90
    - 0
```

Этот пример предназначен для изучения формата.

Не отправляйте неполный набор подписок
на рабочую панель.

Резервный метод: `api_subscribe`.

## api_subscribe_end

Маркер завершения передачи подписок.

### Parameters (api_subscribe_end)

| Parameter | Type | Description |
| --- | --- | --- |
| push_id | string | Subscription push identifier |
| count | int | Total number of bindings sent |

Маркер передаётся после последнего пакета.

Значение count содержит общее число подписок,
а не количество пакетных вызовов.

### Example (api_subscribe_end)

```yaml
action: esphome.example_panel_api_subscribe_end
data:
  push_id: "example-push"
  count: 72
```

В тестовой конфигурации H47E используется
72 подписки в девяти пакетах.

Обработчик завершает регистрацию через sub_push_end.
При необходимости запускается обновление подписок.

Дополнительные ограничения зависят
от конфигурации подсистемы подписок.

## buttons_setup_batch

Пакетная настройка страниц кнопок.

### Parameters (buttons_setup_batch)

| Parameter | Type | Description |
| --- | --- | --- |
| pages | string[] | Button page names |
| page_labels | string[] | Page titles |
| lengths | int[] | Button count per page |
| labels | string[] | Flattened button labels |
| state_values | string[] | Flattened state values |
| confirms | int[] | Confirmation masks per page |
| icon_font | int | Icon font setting |
| temperature_unit | string | Temperature unit |

### Constraints (buttons_setup_batch)

- От одной до четырёх страниц.
- От нуля до восьми кнопок на страницу.
- Максимум 32 кнопки в пакете.
- Повторяющиеся страницы запрещены.
- Поддерживаются buttonpage01–buttonpage04.
- Маски confirms находятся в диапазоне 0–255.
- Длина labels равна длине state_values.
- Сумма lengths равна длине labels.
- Page labels, lengths и confirms соответствуют pages.

Общий размер следующих строковых данных
не превышает 8192 байт:

- temperature_unit
- page_labels
- labels
- state_values

Метод требует сборки с NSPANEL_EASY_SUBSCRIBE.

### Example (buttons_setup_batch)

```yaml
action: esphome.example_panel_buttons_setup_batch
data:
  pages: [buttonpage01, buttonpage02]
  page_labels: ["Living room", "Kitchen"]
  lengths: [2, 1]
  labels: ["Light", "Fan", "Ceiling light"]
  state_values: ["", "", ""]
  confirms: [0, 0]
  icon_font: 8
  temperature_unit: "°C"
```

Пакет содержит две страницы и три кнопки.

Значения labels и state_values распределяются
между страницами согласно lengths.

Одинаковые icon_font и temperature_unit
передаются всем страницам пакета.

## Legacy execution paths

Blueprint сохраняет отдельные вызовы API
для поддерживаемых резервных алгоритмов.

| Batch method | Legacy method |
| --- | --- |
| component_val_batch | component_val |
| component_color_batch | component_color |
| component_text_batch | component_text_list |
| api_subscribe_batch | api_subscribe |
| component_batch | Individual component actions |

Конкретный резервный алгоритм зависит
от соответствующего блока Blueprint.

Отключение пакетного режима не означает
совместимость со всеми старыми прошивками.

## Validation and error handling

Пакетные обработчики проверяют размеры массивов
и поддерживаемые значения перед выполнением.

При обнаружении недопустимых данных обработчик
прекращает обработку соответствующего пакета.

Некоторые ошибки записываются в журнал ESPHome.

Успешное завершение вызова Home Assistant
не подтверждает отрисовку каждого компонента Nextion.

Пакетный API не обеспечивает транзакционный откат.

Резервные ветки Blueprint не гарантируют
автоматический повтор после ошибки транспорта.

## Source code

Исходный код проверенной прошивки:

- [Component API][component-api]
- [Subscription API][subscription-api]
- [Button pages API][button-api]
- [Firmware commit][firmware]

Проверенный Blueprint:

- [Blueprint 9.3.5][blueprint]

[component-api]: https://github.com/h47e/H47E-NSPanel-Easy/blob/d9b211fd/esphome/nspanel_esphome_api.yaml
[subscription-api]: https://github.com/h47e/H47E-NSPanel-Easy/blob/d9b211fd/esphome/nspanel_esphome_api_subscribe.yaml
[button-api]: https://github.com/h47e/H47E-NSPanel-Easy/blob/d9b211fd/esphome/nspanel_esphome_page_buttons.yaml
[firmware]: https://github.com/h47e/H47E-NSPanel-Easy/commit/d9b211fd
[blueprint]: https://github.com/h47e/H47E-NSPanel-Easy/commit/0107d0f2820cecf85814d2453e9ac613d104a1c9
