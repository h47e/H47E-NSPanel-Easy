# Темы H47E NSPanel EU

[Скачать ZIP с обеими темами и карточкой Home Assistant](https://github.com/h47e/H47E-NSPanel-Easy/releases/download/h47e-themes-0.9/H47E-NSPanel-Themes-0.9.zip)

Для Sonoff NSPanel EU с Nextion NX4832F035, 480×320, альбомная ориентация, H47E Blueprint 9.3.5. Classic 9.3.5 возвращает штатный экран. Nothing Dark 0.9 добавляет белые точечные часы и тёмные страницы. Обе темы используют внутреннюю версию TFT 2026.12.0.

## Настройка

1. В Home Assistant откройте «Инструменты разработчика → Действия». Проверьте наличие действия `esphome.nswhite_upload_tft` с полем `url`. Если в ESPHome задан фиксированный `nextion_update_url`, он имеет приоритет. В этом случае или при отсутствии действия обновите ESP32 один раз с настройками ниже. При уже работающей загрузке по произвольному URL этот шаг пропустите.

   ```yaml
   substitutions:
     include_action_upload_tft: true
     upload_tft_automatically: false
     nextion_update_url: ""
     nextion_update_base_url: "https://raw.githubusercontent.com/h47e/H47E-NSPanel-Easy/refs/tags/h47e-v9.3.5-rc.1/hmi"
   ```

2. Из ZIP скопируйте папку `www/nspanel-themes` в `/config/www/nspanel-themes`. Файлы в `/local/` доступны без авторизации. Поместите туда только два TFT.
3. Скопируйте `nspanel_themes.yaml` в `/config/`. В нём замените `homeassistant.local` на IP Home Assistant в локальной сети и проверьте порт. Для другой панели замените `esphome.nswhite_upload_tft` на имя её действия. Нужен прямой HTTP-доступ с панели без перенаправлений, с поддержкой HEAD и Range.
4. Добавьте пакет в существующий раздел `homeassistant` файла `configuration.yaml`. Если уже используется `packages: !include_dir_named packages`, просто переместите файл пакета в `/config/packages/` и пропустите фрагмент ниже.

   ```yaml
   homeassistant:
     packages:
       nspanel_themes: !include nspanel_themes.yaml
   ```

5. Проверьте конфигурацию и перезапустите Home Assistant. На панели управления добавьте ручную карточку и вставьте содержимое `theme_card.yaml`.

## Смена и возврат темы

Список показывает выбранную для установки тему. Выбор сам по себе ничего не записывает. Нажмите «Установить выбранную тему» и подтвердите. Будет записан весь TFT. Не отключайте питание и не запускайте повторную установку до перезапуска экрана. Для возврата выберите Classic 9.3.5 и повторите установку.

Для заставки Nothing Dark используйте обычную заставку без chips, шрифт 12, белый цвет 65535, тему 0 и ненулевую яркость сна. Для показанного главного экрана включите home_page_simple.

## Сравнение тем в симуляторе

| Classic 9.3.5 | Nothing Dark 0.9 |
| :---: | :---: |
| ![Заставка · Classic](classic-screensaver.png) | ![Заставка · Nothing Dark](02-screensaver.png) |
| ![Главный экран · Classic](classic-home_simple.png) | ![Главный экран · Nothing Dark](37-home_simple.png) |
| ![Освещение · Classic](classic-light.png) | ![Освещение · Nothing Dark](20-light.png) |

[Исходники Nothing Dark](../../../h47e/themes/nothing-0.9/) · [Штатный TFT](../../../hmi/nspanel_landscape.tft)
