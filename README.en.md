<!-- markdownlint-disable MD033 MD041 -->

<p align="center">
  <img src="docs/h47e/branding/banner.svg" alt="H47E NSPanel Easy" width="100%">
</p>

## Choose a theme for NSPanel EU

[ESPHome example](examples/h47e/nswhite.yaml) · [Setup guide in Russian](docs/h47e/themes/README.md)

The panel downloads the TFT directly from GitHub Releases. Add the theme package after the base package as shown in the example. Remove any local `nextion_update_url` override, even an empty one. Choose a theme in `substitutions`.

```yaml
  h47e_theme: "nothing_light"  # classic | nothing_dark | nothing_light
```

Upgrading from 0.9 or 0.10? Change the tag on the `themes_eu` line to `@h47e-themes-light-0.2`. Keep the base package at `h47e-v9.3.5-rc.1`.

Install the ESP32 firmware after changing the theme, then press **Update TFT display** once. Keep power connected until the display restarts.

Simulator screenshots with sample data, from top to bottom — home, lighting and screensaver.

| Classic 9.3.5 | Nothing Dark 0.10 | Nothing Light 0.2 |
| :---: | :---: | :---: |
| `classic` | `nothing_dark` | `nothing_light` |
| ![Home · Classic](docs/h47e/themes/classic-home_simple.png) | ![Home · Nothing Dark](docs/h47e/themes/37-home_simple.png) | ![Home · Nothing Light](docs/h47e/themes/light-home_simple.png) |
| ![Lights · Classic](docs/h47e/themes/classic-light.png) | ![Lights · Nothing Dark](docs/h47e/themes/20-light.png) | ![Lights · Nothing Light](docs/h47e/themes/light-light.png) |
| ![Screensaver · Classic](docs/h47e/themes/classic-screensaver.png) | ![Screensaver · Nothing Dark](docs/h47e/themes/02-screensaver.png) | ![Screensaver · Nothing Light](docs/h47e/themes/02-screensaver.png) |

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

A customized edition of NSPanel Easy for local smart home
control through Home Assistant.

Designed for the SONOFF NSPanel EU with a 480 × 320
Nextion display.

Development focuses on:

- Convenient everyday smart home control.
- Reduced API call count.
- Faster panel initialization.
- Compatibility and preserved legacy execution paths.

## Features

| Area | Features |
| --- | --- |
| Home screen | Configurable tiles, icons and colors |
| Lighting | Groups, brightness, RGB and color temperature |
| Climate | Room temperature and humidity |
| Weather | Current conditions and forecasts |
| Navigation | Device pages and custom actions |
| Hardware buttons | Short, double and long press |
| Energy saving | Display brightness and screensaver |
| Diagnostics | ESP32 memory, Wi-Fi and loop time |

Available device controls depend on the capabilities
of their Home Assistant entities.

## Interface

<p align="center">
  <img src="docs/h47e/screenshots/home-panel.jpg" width="380" alt="SONOFF NSPanel EU">
</p>

| Home screen | Lighting |
| --- | --- |
| ![Home](docs/h47e/screenshots/home.jpg) | ![Lighting](docs/h47e/screenshots/lighting.jpg) |

| Climate | RGB control |
| --- | --- |
| ![Climate](docs/h47e/screenshots/climate.jpg) | ![RGB](docs/h47e/screenshots/rgb.jpg) |

Photographs were taken on a physical SONOFF NSPanel EU.

Perspective was corrected without recreating the interface.

[Full interface gallery](docs/h47e/screenshots/README.md)

## Performance

Blueprint 9.3.5 benchmark results from December 12, 2026.

| Metric | Result |
| --- | ---: |
| Initialization API calls | 47 |
| API call reduction from the original profile | 70.06% |
| Mean initialization | 496.90 ms |
| Mean settings transfer | 413.89 ms |
| Initialization P95 | 560.21 ms |
| Successful initialization runs | 20 of 20 |
| Distinct Jinja templates | 700 |
| H47E regression tests | 22 |

### Blueprint evolution

| Version | API calls | Mean initialization |
| --- | ---: | ---: |
| 9.3.2 | 55 | 644.93 ms |
| 9.3.3 | 54 | 567.68 ms |
| 9.3.4 | 48 | 496.24 ms |
| 9.3.5 | 47 | 496.90 ms |

Results were measured on a single test installation.
Performance may differ on other devices.

Initialization timing is based on Home Assistant events.
It does not measure complete Nextion display rendering.

## Architecture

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

| Component | Purpose |
| --- | --- |
| Blueprint | Settings, events and automations |
| ESPHome | ESP32 control and communication |
| Nextion TFT | User interface |
| Performance Monitor | Benchmarking and diagnostics |

Components can be updated independently when their
versions are confirmed to be compatible.

## Compatibility

| Component | Tested configuration |
| --- | --- |
| Device | SONOFF NSPanel EU |
| Display | Nextion 480 × 320 |
| Blueprint | H47E 9.3.5 |
| ESPHome firmware version | 2026.12.0 |
| TFT version | 2026.12.0 |
| Framework | ESP-IDF |
| Performance Monitor | 1.8.1 |

Firmware and TFT versions are reported by panel diagnostics.
Batch APIs require compatible H47E firmware.

NSPanel Pro is not supported.
The US edition has not been separately validated.

## Installation

### New panel

Follow the original NSPanel Easy documentation:

- [Installation](docs/install.md)
- [Migration from Blackymas](docs/migration_from_blackymas.md)

Check H47E component compatibility before proceeding.

### Existing H47E panel

Blueprint 9.3.5 is pinned to the release tag:

[Tested Blueprint 9.3.5](https://github.com/h47e/H47E-NSPanel-Easy/tree/h47e-v9.3.5-rc.1)

Back up the existing Blueprint.
Replace the file in its current Home Assistant directory.
Reload automations after installation.

Do not create a second automation for the same panel.
Avoid unnecessary firmware or TFT updates.

A public stable release has not yet been published.

## Performance Monitor

Performance measurements use a separate companion project:

[NSPanel Performance Monitor](https://github.com/h47e/nspanel-performance-monitor)

Features include:

- Initialization and API profiling.
- Benchmark series.
- Page transition RTT tests.
- Blueprint version comparison.
- ESP32 diagnostics.
- JSON export.

## Automated tests

H47E Blueprint CI provides independent validation.

Checks include:

- YAML lint.
- Distinct Jinja template budget.
- Batch API payload generation.
- Batched and legacy home controls equivalence.
- Color and icon planning.
- Legacy execution path selection.

Run tests locally:

```bash
python -m pip install -r .github/requirements.txt

python -m unittest discover \
  -s h47e/tests \
  -p 'test_*.py' \
  -v
```

The tests emulate the required Home Assistant functions.
They do not replace physical device testing.

[GitHub Actions](https://github.com/h47e/H47E-NSPanel-Easy/actions)

## Documentation

- [Development guide](docs/h47e/development.md)

- [Installation and updates](docs/h47e/installation.md)
- [Compatibility matrix](docs/h47e/compatibility.md)

- [Batch API](docs/h47e/api.md)

- [Performance](docs/h47e/performance.md)
- [Architecture](docs/h47e/architecture.md)

- [H47E changelog](CHANGELOG.h47e.md)
- [Interface screenshots](docs/h47e/screenshots/README.md)
- [Recovery guide](docs/h47e/recovery.md)
- [Upstream documentation](README.upstream.md)
- [Previous documentation archive](docs/h47e/archive/README-9.0.7.md)

Archived instructions may reference outdated versions
and development branches.

## Project status

Blueprint 9.3.5 is being prepared for release.

Initialization, batch APIs and ESP32 diagnostics have
been tested. Local and remote automated checks have passed.

Complete physical interface testing, light theme validation
and recovery testing remain part of release preparation.

## Credits and license

H47E NSPanel Easy is based on NSPanel Easy.

- Original author: Edward Firmo.
- [Upstream project](https://github.com/edwardtfn/NSPanel-Easy)
- [H47E edition](https://github.com/h47e/H47E-NSPanel-Easy)
- [MIT license](LICENSE)

Original attribution is preserved.
Third-party components retain their respective licenses.
