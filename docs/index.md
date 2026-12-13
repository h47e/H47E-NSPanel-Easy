---
description: H47E NSPanel Easy — локальное управление умным домом.
hide:
  - navigation
  - toc
---

<!-- markdownlint-disable MD033 MD041 -->

<div class="pe-hero h47e-hero" markdown>

<div class="pe-hero-text" markdown>

<span class="h47e-release">BLUEPRINT 9.3.5 · RELEASE CANDIDATE</span>

# H47E NSPanel Easy

Управление умным домом через SONOFF NSPanel.

Модификация NSPanel Easy с собственным интерфейсом,
оптимизированным Blueprint и пакетной передачей данных.

Панель работает локально через Home Assistant и ESPHome.

[Установка](h47e/installation.md){ .md-button .md-button--primary }
[Релиз RC.1](https://github.com/h47e/H47E-NSPanel-Easy/releases/tag/h47e-v9.3.5-rc.1){ .md-button }

</div>

<div class="pe-hero-image h47e-panel" markdown>

![Физическая SONOFF NSPanel EU](h47e/screenshots/home-panel.jpg)

</div>

</div>

## Результаты оптимизации

<div class="h47e-metrics" markdown>

<div class="h47e-metric" markdown>

<span class="h47e-metric-value">157 → 47</span>

Вызовы ESPHome API (−70,06%)

</div>

<div class="h47e-metric" markdown>

<span class="h47e-metric-value">40/40</span>

Успешные инициализации RC.1

</div>

<div class="h47e-metric" markdown>

<span class="h47e-metric-value">22/22</span>

Регрессионные тесты

</div>

<div class="h47e-metric" markdown>

<span class="h47e-metric-value">700</span>

Уникальных шаблонов Blueprint

</div>

</div>

[Методика измерений и результаты](h47e/performance.md)

## Интерфейс панели

<div class="grid cards h47e-screens" markdown>

- **Главный экран**

    ---

    ![Главный экран](h47e/screenshots/home.jpg)

- **Управление освещением**

    ---

    ![Освещение](h47e/screenshots/lighting.jpg)

- **Управление климатом**

    ---

    ![Климат](h47e/screenshots/climate.jpg)

- **Цвет и яркость**

    ---

    ![RGB](h47e/screenshots/rgb.jpg)

</div>

[Все фотографии интерфейса](h47e/screenshots/gallery.md){ .md-button }

## Возможности H47E

<div class="grid cards" markdown>

- :material-home-outline: **Home Simple**

    ---

    Компактный главный экран с пользовательскими плитками.

- :material-lightbulb-on-outline: **Освещение**

    ---

    Управление яркостью, цветом и группами светильников.

- :material-lightning-bolt-outline: **Batch API**

    ---

    Пакетная передача настроек сокращает число вызовов ESPHome.

- :material-chart-line: **Диагностика**

    ---

    Измерение времени инициализации и переходов между страницами.

</div>

## Начало работы

<div class="pe-steps" markdown>

1. **Проверьте совместимость.**
   [Поддерживаемое оборудование](h47e/compatibility.md).
2. **Подготовьте компоненты H47E.**
   [Инструкция по установке](h47e/installation.md).
3. **Проверьте работу панели.**
   [Performance Monitor](https://github.com/h47e/nspanel-performance-monitor).

</div>

!!! warning "Предварительный релиз"

    Версия 9.3.5 RC.1 проходит испытания.
    Модифицированный TFT проверен на SONOFF NSPanel EU.
    Не используйте его на других моделях без проверки.

## Документация и исходный код

<div class="grid cards" markdown>

- :material-book-open-outline: **Документация**

    ---

    [Архитектура](h47e/architecture.md),
    [Batch API](h47e/api.md),
    [восстановление](h47e/recovery.md).

- :fontawesome-brands-github: **GitHub**

    ---

    [Исходный код](https://github.com/h47e/H47E-NSPanel-Easy)
    и [сообщения об ошибках](https://github.com/h47e/H47E-NSPanel-Easy/issues).

- :material-source-fork: **Оригинальный проект**

    ---

    H47E основан на NSPanel Easy.
    Автор оригинального проекта — Edward Firmo.

    [English documentation](upstream-index.md)

</div>

Проект распространяется по лицензии MIT.

<!-- markdownlint-enable MD033 MD041 -->
