# H47E NSPanel Easy — Installation

[Главная страница](https://github.com/h47e/H47E-NSPanel-Easy/blob/h47e-v9.3.5-rc.1/README.md) |
[Совместимость](compatibility.md) |
[Восстановление](recovery.md)

## Требования

- SONOFF NSPanel EU.
- Работающий Home Assistant.
- ESPHome Device Builder.
- Совместимая прошивка H47E.
- Совместимый файл Nextion TFT.
- Доступ к локальной сети.

NSPanel Pro не поддерживается.

## Выбор способа установки

| Current configuration | Recommended action |
| --- | --- |
| New NSPanel | Follow upstream installation |
| Blackymas | Follow upstream migration |
| Original NSPanel Easy | Verify H47E compatibility |
| Existing H47E panel | Update required components |
| H47E Blueprint 9.3.4 | Blueprint-only update |

## Первоначальная установка

Используйте инструкции оригинального проекта:

- [Installation](../install.md)
- [Migration from Blackymas](../migration_from_blackymas.md)

Перед установкой компонентов H47E проверьте
матрицу совместимости.

Не используйте исторические примеры конфигурации
без проверки указанных версий и веток.

Перед подключением USB-UART полностью отключите
панель от сетевого напряжения.

## Резервное копирование

Перед обновлением сохраните:

- Рабочий Blueprint.
- Конфигурацию автоматизации.
- Конфигурацию ESPHome.
- Рабочий TFT.
- Ссылки на используемые коммиты.
- Пользовательские сценарии Home Assistant.

Пароли и ключи API храните отдельно.

## Установка Blueprint 9.3.5

Этот способ предназначен для существующей
совместимой установки H47E.

Исходный коммит испытаний:

0107d0f2820cecf85814d2453e9ac613d104a1c9

### Step 1 — Download and backup

Выполните команды в терминале Home Assistant.

Не выполняйте их в терминале рабочего компьютера.

Проверьте фактический путь существующего Blueprint.

В примере используется каталог h47e.

```bash
(
set -eu

DIR="/config/blueprints/automation/h47e"
FILE="$DIR/nspanel_easy_blueprint.yaml"
TMP="$FILE.download"

REPO="https://raw.githubusercontent.com/h47e/H47E-NSPanel-Easy"
RELEASE="h47e-v9.3.5-rc.1"

SHA="e6a305f9b23d47ce45af34bb82cca0c9bf49aeef4546bc86ccd527ea27e421b3"

test -f "$FILE"

trap 'rm -f "$TMP"' EXIT

curl -fL \
  "$REPO/refs/tags/$RELEASE/nspanel_easy_blueprint.yaml" \
  -o "$TMP"

echo "$SHA  $TMP" | sha256sum -c -

mkdir -p /config/blueprint-backups

BACKUP="/config/blueprint-backups/nspanel-$(date +%Y%m%d-%H%M%S).yaml"

cp -p "$FILE" "$BACKUP"

mv "$TMP" "$FILE"

echo "Backup: $BACKUP"

echo "$SHA  $FILE" | sha256sum -c -
)
```

Сохраните путь созданной резервной копии.

Не изменяйте расположение существующего Blueprint
без соответствующего изменения автоматизации.

### Step 2 — Reload automations

Откройте Home Assistant:

Инструменты разработчика → Действия.

Выполните:

```yaml
action: automation.reload
data: {}
```

Убедитесь, что автоматизация NSPanel доступна.

Не создавайте вторую автоматизацию
для уже настроенной панели.

### Step 3 — Initialize the panel

Запустите инициализацию через Performance Monitor.

При отсутствии монитора используйте штатный
способ повторной инициализации своей панели.

Проверьте отсутствие ошибок в Home Assistant
и журнале ESPHome.

### Step 4 — Functional validation

Проверьте следующие функции:

- Главный экран.
- Переходы между страницами.
- Освещение и группы устройств.
- Яркость и цветовую температуру.
- RGB при поддержке устройством.
- Отображение температуры и влажности.
- Погоду.
- Физические кнопки.
- Подтверждение пользовательских действий.
- Заставку.
- Восстановление подключения.

Количество вызовов API зависит от конфигурации.

Значение 47 относится к тестовой установке H47E.

## Обновление ESPHome

Обновляйте прошивку только при необходимости.

Сохраните текущую конфигурацию ESPHome.

Укажите проверенные версии удалённых пакетов.

Сохраните существующие параметры API и OTA.

После изменения конфигурации:

1. Validate.
2. Clean Build Files.
3. Install.
4. Wirelessly.

Беспроводная установка требует работающего OTA.

Для первоначальной прошивки используйте
соответствующую инструкцию оригинального проекта.

## Обновление TFT

Используйте файл для своей модели NSPanel.

Проверьте совместимость TFT и прошивки.

Убедитесь в доступности файла по указанному URL.

Запустите Update TFT display.

Не отключайте питание во время обновления.

## Установка Performance Monitor

Performance Monitor устанавливается отдельно.

Используйте инструкцию его репозитория:

[NSPanel Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)

Монитор не является обязательным компонентом
для работы NSPanel.

## Откат изменений

Если после обновления появились ошибки,
восстановите сохранённый Blueprint.

Перезагрузите автоматизации Home Assistant.

Повторите инициализацию панели.

Полная инструкция:

[Recovery](recovery.md)

## Обновление отдельных компонентов

| Component | Required action |
| --- | --- |
| Blueprint | Replace file and reload automations |
| ESPHome | Build and install firmware |
| TFT | Update display |
| Performance Monitor | Update frontend card |
| Documentation | No panel update required |

Не обновляйте одновременно несколько компонентов
во время сравнительных испытаний.

## Статус выпуска

Blueprint 9.3.5 проходит подготовку к релизу.

Инструкция обновления проверена
на существующей установке H47E.

Полная установка с чистого устройства
для этой комбинации компонентов ещё не проверена.

## Готовые бинарные прошивки

Файлы из каталога prebuilt не подтверждены
как сборки H47E 9.3.5.

Используйте сборку ESPHome из исходного кода
соответствующего релизного тега.
