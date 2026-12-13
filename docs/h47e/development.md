# H47E NSPanel Easy — Development

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md) |
[Архитектура](architecture.md) |
[Batch API](api.md)

## Среда разработки

Рекомендуемые инструменты:

- Linux или WSL.
- Git.
- Python 3.11 или 3.12.
- ESPHome Device Builder.
- Home Assistant.
- Физическая SONOFF NSPanel EU.
- NSPanel Performance Monitor.

Физическая панель не требуется для запуска
локальных тестов Blueprint.

## Структура репозитория

```text
H47E-NSPanel-Easy/
├── .github/
│   ├── scripts/
│   ├── workflows/
│   └── requirements.txt
├── components/
├── docs/
│   └── h47e/
├── esphome/
├── examples/
├── h47e/
│   ├── tests/
│   └── tools/
├── hmi/
├── nspanel_easy_blueprint.yaml
├── nspanel_esphome.yaml
├── README.md
├── README.en.md
└── CHANGELOG.h47e.md
```

## Подготовка окружения

```bash
git clone https://github.com/h47e/H47E-NSPanel-Easy.git

cd H47E-NSPanel-Easy

python3 -m venv .venv

source .venv/bin/activate

python -m pip install -r .github/requirements.txt
```

Перед разработкой выберите нужную ветку проекта.

Не используйте случайную комбинацию версий
Blueprint, ESPHome и TFT.

## Правила разработки

- Сохранять существующие идентификаторы настроек.
- Сохранять пользовательские автоматизации.
- Не менять порядок действий без проверки.
- Проверять совместимость пакетных методов.
- Сохранять резервные алгоритмы.
- Не увеличивать лимит шаблонов без обоснования.
- Не публиковать пароли и локальные конфигурации.
- Разделять изменения прошивки и Blueprint.
- Проверять производительность после оптимизации.

## Локальные проверки

### YAML lint

```bash
python -m yamllint \
  -c .rules/yamllint.yml \
  nspanel_easy_blueprint.yaml
```

Ожидаемый результат: отсутствие ошибок.

### Blueprint metrics

```bash
python .github/scripts/blueprint_metrics.py \
  nspanel_easy_blueprint.yaml \
  --max-distinct 700
```

Текущий лимит составляет 700 уникальных шаблонов.

Это ограничение проекта, а не Home Assistant.

### H47E regression tests

```bash
python -m unittest discover \
  -s h47e/tests \
  -p 'test_*.py' \
  -v
```

## Набор тестов H47E

| Test file | Methods |
| --- | ---: |
| test_blueprint.py | 5 |
| test_home_controls.py | 3 |
| test_home_appearance.py | 14 |
| Total | 22 |

### test_blueprint.py

Проверяет лимит шаблонов и формирование
пакетов API.

Включает настройки страниц кнопок,
форматирование значений, цвета и иконки.

### test_home_controls.py

Сравнивает пакетный и резервный алгоритмы.

Проверяет все 128 масок подтверждения.

Проверяет календарь, параметры шрифтов
и обработку недоступных устройств.

### test_home_appearance.py

Проверяет формирование цветов и иконок.

Контролирует допустимые диапазоны RGB.

Проверяет ограничения размеров пакетов
и условия выбора резервных веток.

Проверка резервной ветки Home appearance
не является полной имитацией её выполнения.

## Моделирование Home Assistant

Тесты используют Jinja NativeEnvironment.

Некоторые функции Home Assistant
добавляются в тестовое окружение отдельно.

Тестовые реализации применяются только
для проверяемых сценариев.

Они не воспроизводят полностью
внутреннее окружение Home Assistant.

## Оригинальные тесты NSPanel Easy

Оригинальный набор тестов сохранён.

Для сравнения двух версий Blueprint
используются следующие скрипты:

- test_api_subscriptions.py
- test_icon_rules.py
- test_variable_entity.py
- test_weather_variables.py

Они находятся в каталоге `.github/scripts`.

### Проверка эквивалентности

Укажите предыдущий проверенный коммит.

Например, для сравнения 9.3.4 и 9.3.5:

```bash
(
set -euo pipefail

REFERENCE="$(mktemp)"

trap 'rm -f "$REFERENCE"' EXIT

git show \
  6598c2da7624a9898d3fb0bc76ef8d97d619b7c6:nspanel_easy_blueprint.yaml \
  > "$REFERENCE"

for TEST in \
  test_api_subscriptions.py \
  test_icon_rules.py \
  test_variable_entity.py \
  test_weather_variables.py
do
  python ".github/scripts/$TEST" \
    "$REFERENCE" \
    nspanel_easy_blueprint.yaml
done
)
```

Для следующих версий выбирайте соответствующую
проверенную базовую версию.

При намеренном изменении поведения
результаты сравнения необходимо анализировать.

## GitHub Actions

### H47E Blueprint CI

Workflow:

`.github/workflows/validate_h47e.yml`

Запускается при изменении Blueprint,
тестов или связанных файлов CI.

Проверяет:

- YAML lint.
- Постоянные тесты H47E.
- Метрики Blueprint.
- Лимит уникальных шаблонов.

Первый успешный запуск выполнен
для коммита 15deba7.

### Validate Blueprint YAML

Оригинальный workflow проекта сохранён.

Он выполняет дополнительные проверки
при Pull Request.

Тесты эквивалентности сравнивают Blueprint
с целевой веткой Pull Request.

Условия запуска определены
в `.github/workflows/validate_blueprint.yml`.

## Изменение пакетного API

Перед изменением формата пакета
проверьте обработчик ESPHome.

Не превышайте ограничения количества
элементов и размера данных.

Сравните сформированные пакеты
с последовательностью резервных вызовов.

Добавьте тесты для ошибочных данных.

Подробные ограничения:

[Batch API](api.md)

## Разработка ESPHome

Сохраняйте отдельную ветку прошивки.

Используйте конкретный коммит
для воспроизводимой сборки.

После изменения API проверяйте:

- Появление действий в Home Assistant.
- Правильную обработку параметров.
- Ошибочные размеры пакетов.
- Потребление памяти ESP32.
- Выполнение команд Nextion.
- Повторную инициализацию.

## Разработка TFT

Сборка интерфейса выполняется
средствами оригинального проекта.

```bash
bash hmi/dev/scripts/hmi_build.sh nspanel_landscape
```

Не меняйте идентификаторы компонентов Nextion
без проверки связанного кода.

Перед загрузкой TFT проверьте
соответствие модели устройства.

## Исторические инструменты

Каталог `h47e/tools` содержит инструменты,
созданные на разных этапах разработки.

Некоторые скрипты предназначены
для однократного изменения исходных файлов.

Они не являются универсальной системой сборки.

Перед запуском изучите назначение скрипта,
его входные данные и ожидаемую версию исходников.

## Проверка производительности

Перед сравнением версий сохраните
одинаковые условия испытаний.

Выполните серию инициализаций.
Проверьте переходы между страницами.
Сравните показатели памяти ESP32.

[Методика испытаний](performance.md)

## Подготовка релиза

Перед публикацией:

- Проверить YAML.
- Запустить постоянные тесты H47E.
- Запустить оригинальные тесты.
- Проверить метрики Blueprint.
- Проверить физический интерфейс.
- Проверить восстановление подключения.
- Проверить возможность отката.
- Обновить CHANGELOG.
- Обновить документацию.
- Проверить результаты GitHub Actions.

Проверьте рабочую копию Git:

```bash
git diff --check
git status --short
```

Не включайте временные файлы,
резервные копии и диагностические данные.

## Связанные проекты

- [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy)
- [Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)
- [GitHub Actions](https://github.com/h47e/H47E-NSPanel-Easy/actions)
