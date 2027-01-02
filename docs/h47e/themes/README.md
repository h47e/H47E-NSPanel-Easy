# Темы H47E NSPanel EU

Для Sonoff NSPanel EU с Nextion NX4832F035, 480×320, альбомная ориентация, H47E Blueprint 9.3.5. Внутренняя версия всех трёх TFT — 2026.12.0.

[Готовый пример nswhite.yaml](../../../examples/h47e/nswhite.yaml) · [Пакет ESPHome](../../../esphome/h47e_themes_eu.yaml) · [Выпуск с TFT](https://github.com/h47e/H47E-NSPanel-Easy/releases/tag/h47e-themes-light-0.2)

## Однократная настройка ESPHome

Сохраните действующие пароли, ключ API и основной пакет с версией `h47e-v9.3.5-rc.1`. В имеющемся разделе `packages` добавьте **после** блока `remote_package` на том же уровне строку

```yaml
  themes_eu: github://h47e/H47E-NSPanel-Easy/esphome/h47e_themes_eu.yaml@h47e-themes-light-0.2
```

Если пакет `themes_eu` уже подключён, замените его строку. Удалите из локального YAML `nextion_update_url` даже с пустым значением, а также `h47e_tft_base_url`. Параметр `nextion_update_base_url` можно оставить, при выбранной теме он не используется. Сохраните `upload_tft_automatically: false`.

## Выбор одной строкой

Добавьте в существующий раздел `substitutions` одну из строк.

| Оформление | Строка ESPHome |
| --- | --- |
| Nothing Light 0.2 со светлыми рабочими страницами | `h47e_theme: "nothing_light"` |
| Nothing Dark 0.10 с точечными часами | `h47e_theme: "nothing_dark"` |
| Штатная Classic 9.3.5 | `h47e_theme: "classic"` |

1. После каждого изменения выполните **Validate** и **Install** в ESPHome. ESP32 запомнит адрес выбранного TFT в прошивке.
2. Убедитесь, что выбрана модель NSPanel EU. Нажмите штатную кнопку **Update TFT display** один раз. Не отключайте питание до перезапуска экрана.
3. Для возврата измените значение на `classic` и повторите оба шага.

ESP32 нужен доступ к GitHub и серверу файлов GitHub Releases по HTTPS. Пакет увеличивает буфер отправки HTTP до 2048 байт для длинного адреса после перенаправления. Проверено со сборкой ESPHome 2026.11.3 и ESP-IDF. Хранить TFT в Home Assistant не требуется.

Выбранный адрес имеет приоритет и для действия `upload_tft`. Старую карточку с локальными адресами и кнопку Install TFT theme в этом режиме не используйте. Пакет предназначен только для EU в альбомной ориентации.

В Nothing Light 0.2 сохранена чёрная заставка с белыми точечными часами. Для обеих тем Nothing используйте обычную заставку без chips, шрифт 12, белый цвет 65535, тему 0 и ненулевую яркость сна. Для показанного главного экрана включите home_page_simple.

## Сравнение тем в симуляторе

| Classic 9.3.5 | Nothing Dark 0.10 | Nothing Light 0.2 |
| :---: | :---: | :---: |
| `classic` | `nothing_dark` | `nothing_light` |
| ![Главный экран · Classic](classic-home_simple.png) | ![Главный экран · Nothing Dark](37-home_simple.png) | ![Главный экран · Nothing Light](light-home_simple.png) |
| ![Освещение · Classic](classic-light.png) | ![Освещение · Nothing Dark](20-light.png) | ![Освещение · Nothing Light](light-light.png) |
| ![Заставка · Classic](classic-screensaver.png) | ![Заставка · Nothing Dark](02-screensaver.png) | ![Заставка · Nothing Light](02-screensaver.png) |

![Освещение в Nothing Light 0.2](light-mikk.png)

[Исходники Nothing Light](../../../h47e/themes/nothing-light-0.2/) · [Исходники Nothing Dark](../../../h47e/themes/nothing-0.10/) · [Штатный TFT](../../../hmi/nspanel_landscape.tft)
