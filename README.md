<!-- markdownlint-disable MD033 MD041 -->

<p align="center">
  <img src="docs/h47e/branding/banner.svg" alt="H47E NSPanel Easy" width="100%">
</p>

## Выбор темы для NSPanel EU

[Пример ESPHome](examples/h47e/nswhite.yaml) · [Как подключить пакет тем](docs/h47e/themes/README.md)

Панель скачивает TFT напрямую из GitHub Releases. Подключите пакет тем после основного пакета и удалите из своей конфигурации `nextion_update_url`, даже если строка пустая. В разделе `substitutions` выберите тему одной строкой.

```yaml
  h47e_theme: "nothing_light"  # classic | nothing_dark | nothing_light
```

При переходе с 0.9 или 0.10 замените тег в строке `themes_eu` на `@h47e-themes-light-0.2`. Для основного пакета оставьте `h47e-v9.3.5-rc.1`.

После изменения темы установите прошивку ESP32 через ESPHome и один раз нажмите **Update TFT display**. Не отключайте питание до перезапуска дисплея.

На снимках симулятора с тестовыми данными сверху вниз показаны главный экран, управление светом и заставка.

| Classic 9.3.5 | Nothing Dark 0.10 | Nothing Light 0.2 |
| :---: | :---: | :---: |
| `classic` | `nothing_dark` | `nothing_light` |
| ![Главный экран · Classic](docs/h47e/themes/classic-home_simple.png) | ![Главный экран · Nothing Dark](docs/h47e/themes/37-home_simple.png) | ![Главный экран · Nothing Light](docs/h47e/themes/light-home_simple.png) |
| ![Освещение · Classic](docs/h47e/themes/classic-light.png) | ![Освещение · Nothing Dark](docs/h47e/themes/20-light.png) | ![Освещение · Nothing Light](docs/h47e/themes/light-light.png) |
| ![Заставка · Classic](docs/h47e/themes/classic-screensaver.png) | ![Заставка · Nothing Dark](docs/h47e/themes/02-screensaver.png) | ![Заставка · Nothing Light](docs/h47e/themes/02-screensaver.png) |

<p align="center">
  <a href="README.md">Русский</a> |
  <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Blueprint-9.3.5-26A69A" alt="Blueprint">
  <img src="https://img.shields.io/badge/Status-Release_Candidate-orange" alt="Status">
  <img src="https://img.shields.io/badge/License-MIT-blue" alt="License">
  <img src="https://img.shields.io/badge/Framework-ESP--IDF-green" alt="Framework">
  <img src="https://img.shields.io/badge/Tests-22_passed-22C55E" alt="Tests">
</p>

# H47E NSPanel Easy

Модификация NSPanel Easy для локального управления умным
домом через Home Assistant.

Проект предназначен для SONOFF NSPanel EU.
Интерфейс работает на дисплее Nextion 480 × 320.

Основные направления разработки:

- Удобное повседневное управление умным домом.
- Сокращение количества вызовов API.
- Ускорение инициализации панели.
- Сохранение совместимости и резервных алгоритмов.

## Возможности

| Раздел | Возможности |
| --- | --- |
| Главный экран | Настраиваемые плитки, иконки и цвета |
| Освещение | Группы, яркость, RGB, цветовая температура |
| Климат | Температура и влажность помещений |
| Погода | Текущие условия и прогноз |
| Навигация | Страницы устройств и пользовательские действия |
| Физические кнопки | Короткое, двойное и длительное нажатие |
| Энергосбережение | Яркость дисплея и режим заставки |
| Диагностика | Память ESP32, Wi-Fi, время цикла |

Функции отдельных устройств зависят от возможностей
соответствующих сущностей Home Assistant.

## Интерфейс

<p align="center">
  <img src="docs/h47e/screenshots/home-panel.jpg" width="380" alt="SONOFF NSPanel EU">
</p>

| Главный экран | Освещение |
| --- | --- |
| ![Home](docs/h47e/screenshots/home.jpg) | ![Lighting](docs/h47e/screenshots/lighting.jpg) |

| Климат | Управление цветом |
| --- | --- |
| ![Climate](docs/h47e/screenshots/climate.jpg) | ![RGB](docs/h47e/screenshots/rgb.jpg) |

Фотографии сделаны на физической SONOFF NSPanel EU.

Перспектива исправлена без перерисовки интерфейса.

[Полная галерея интерфейса](docs/h47e/screenshots/README.md)

## Производительность

Результаты испытаний Blueprint 9.3.5 от 12 декабря 2026 года.

| Показатель | Результат |
| --- | ---: |
| Вызовы API при инициализации | 47 |
| Сокращение вызовов относительно исходного профиля | 70,06% |
| Средняя инициализация | 496,90 мс |
| Средняя передача настроек | 413,89 мс |
| P95 инициализации | 560,21 мс |
| Успешные инициализации | 20 из 20 |
| Уникальные шаблоны Jinja | 700 |
| Постоянные тесты H47E | 22 |

### Развитие Blueprint

| Версия | Вызовы API | Средняя инициализация |
| --- | ---: | ---: |
| 9.3.2 | 55 | 644,93 мс |
| 9.3.3 | 54 | 567,68 мс |
| 9.3.4 | 48 | 496,24 мс |
| 9.3.5 | 47 | 496,90 мс |

Показатели получены на одной тестовой установке.
Они не гарантируют аналогичную скорость на другой панели.

Время инициализации измеряется по событиям Home Assistant.
Оно не равно времени завершения отрисовки Nextion.

## Архитектура

```mermaid
flowchart LR
    HA[Home Assistant] --> BP[Blueprint]
    BP --> API[ESPHome API]
    API --> ESP[ESP32]
    ESP --> TFT[Nextion TFT]
    TFT --> ESP
    ESP --> HA
    HA --> MON[Performance Monitor]
```

| Компонент | Назначение |
| --- | --- |
| Blueprint | Настройки, события и автоматизации |
| ESPHome | Управление ESP32 и обмен данными |
| Nextion TFT | Пользовательский интерфейс |
| Performance Monitor | Измерения и диагностика |

Компоненты обновляются независимо при подтверждённой
совместимости их версий.

## Совместимость

| Компонент | Проверенная конфигурация |
| --- | --- |
| Устройство | SONOFF NSPanel EU |
| Дисплей | Nextion 480 × 320 |
| Blueprint | H47E 9.3.5 |
| Версия ESPHome firmware | 2026.12.0 |
| Версия TFT | 2026.12.0 |
| Framework | ESP-IDF |
| Performance Monitor | 1.8.1 |

Версии прошивки и TFT указаны по данным диагностики панели.
Для пакетного API требуется совместимая прошивка H47E.

NSPanel Pro не поддерживается.
Американская версия NSPanel отдельно не проверялась.

## Установка

### Новая панель

Для первоначальной установки используйте документацию
оригинального проекта NSPanel Easy:

- [Установка](docs/install.md)
- [Миграция с Blackymas](docs/migration_from_blackymas.md)

Затем проверьте совместимость компонентов H47E.

### Обновление существующей панели H47E

Blueprint 9.3.5 закреплён за релизным тегом:

[Проверенная версия Blueprint 9.3.5](https://github.com/h47e/H47E-NSPanel-Easy/tree/h47e-v9.3.5-rc.1)

Перед обновлением сохраните существующий Blueprint.
Замените файл в его текущем каталоге Home Assistant.
Затем перезагрузите автоматизации.

Не создавайте вторую автоматизацию для той же панели.
Не обновляйте прошивку или TFT без необходимости.

Публичный стабильный выпуск пока не опубликован.

## Performance Monitor

Для измерения производительности используется отдельный проект:

[NSPanel Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)

Монитор поддерживает:

- Профилирование инициализации и вызовов API.
- Серии тестов производительности.
- RTT-тесты переходов между страницами.
- Сравнение версий Blueprint.
- Диагностику ESP32.
- Экспорт результатов в JSON.

## Автоматические тесты

В проекте используется отдельный workflow H47E Blueprint CI.

Проверки включают:

- YAML lint.
- Лимит уникальных шаблонов Jinja.
- Формирование пакетных API-команд.
- Эквивалентность пакетного и резервного Home controls.
- Формирование цветов и иконок.
- Условия выбора резервного алгоритма.

Локальный запуск:

```bash
python -m pip install -r .github/requirements.txt

python -m unittest discover \
  -s h47e/tests \
  -p 'test_*.py' \
  -v
```

Тесты моделируют необходимые функции Home Assistant.
Они не заменяют испытания физической панели.

[GitHub Actions](https://github.com/h47e/H47E-NSPanel-Easy/actions)

## Документация

- [Руководство разработчика](docs/h47e/development.md)

- [Установка и обновление](docs/h47e/installation.md)
- [Матрица совместимости](docs/h47e/compatibility.md)

- [Пакетный API](docs/h47e/api.md)

- [Производительность](docs/h47e/performance.md)
- [Архитектура](docs/h47e/architecture.md)

- [История изменений H47E](CHANGELOG.h47e.md)
- [Фотографии интерфейса](docs/h47e/screenshots/README.md)
- [Аварийное восстановление](docs/h47e/recovery.md)
- [Оригинальная документация](README.upstream.md)
- [Архив прежней документации](docs/h47e/archive/README-9.0.7.md)

Архив содержит исторические инструкции.
Указанные там версии и адреса могут быть устаревшими.

## Статус проекта

Blueprint 9.3.5 находится на этапе подготовки релиза.

Проверены инициализация, пакетные API и диагностика ESP32.
Выполнены локальные и удалённые автоматические тесты.

Полная проверка физического интерфейса, светлой темы
и сценариев восстановления остаётся частью подготовки релиза.

## Авторы и лицензия

H47E NSPanel Easy основан на проекте NSPanel Easy.

- Оригинальный автор: Edward Firmo.
- [Оригинальный проект](https://github.com/edwardtfn/NSPanel-Easy)
- [Модификация H47E](https://github.com/h47e/H47E-NSPanel-Easy)
- [Лицензия MIT](LICENSE)

Оригинальные сведения об авторстве сохранены.
Для сторонних компонентов действуют их собственные лицензии.
