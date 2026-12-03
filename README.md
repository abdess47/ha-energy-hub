# ha-energy-hub

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-energy-hub/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-energy-hub/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-energy-hub/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-energy-hub/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-energy-hub/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-energy-hub/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-energy-hub)](https://github.com/juju35/ha-energy-hub/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-energy-hub/blob/main/LICENSE)
[![User guide](https://img.shields.io/badge/User%20guide-read-ef9f27?logo=readthedocs&logoColor=white)](https://juju35.github.io/ha-energy-hub/)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/custom_components/energy_hub/brand/icon.png" alt="Energy Hub" width="120"></p>

A Home Assistant integration that adds an **Energy Hub** panel to the sidebar for your **solar installation**: what your panels produce, what your home uses, how your batteries are doing, how much you lose and how much you save.

It works with the solar, battery and meter integrations you already have and finds them by itself: install it, and the panel fills in.

<p align="center"><a href="https://juju35.github.io/ha-energy-hub/"><img src="https://img.shields.io/badge/%F0%9F%93%96%20Read%20the%20user%20guide-ef9f27?style=for-the-badge" alt="Read the user guide" height="36"></a></p>
<p align="center"><b>New to Energy Hub?</b> The <a href="https://juju35.github.io/ha-energy-hub/">user guide</a> walks you through installing, checking the detection and completing your setup, step by step.</p>

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-energy-hub&category=integration)

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-overview.png" alt="Energy Hub overview" width="640">

> [!NOTE]
> No solar panels yet? Turn on the **demo mode** to try every screen.
> The detection profiles are still **beta**: they were written from each integration's documentation. If you own one of the supported devices, please [tell us if it works](https://github.com/juju35/ha-energy-hub/issues/new?template=profile_validation.md).

## Features

A ready-made sidebar panel (no dashboard to build), with six tabs:

| Tab | What you see |
|---|---|
| **Overview** | Live energy flow (solar, home, batteries, grid, large consumers), today's self-consumption, savings and losses, production chart over a day, 7 days, 30 days or 12 months, current alerts |
| **Production** | Panel performance, yield of each panel on a roof drawing, string comparison, 12 months against expected |
| **Batteries** | All your batteries, any brand: charge, autonomy, health over time, and the cells as a heat map |
| **Losses** | Where the production goes: clipping, shading, soiling, export limitation, with their causes and events |
| **Finances** | Payback date, gains so far, bill with and without solar, and a comparison of the EDF offers on your real usage |
| **Settings** | Detected sources, installation layout, configuration checks, tariffs, alert rules, and the YAML to copy |

And also:

- **Automatic detection** from the Energy dashboard and 27 integration profiles; YAML to override anything
- **Loss detection** using proven PV monitoring methods (see [How it works](#how-it-works))
- **Large consumers** (EV charger, heat pump, water heater…) shown apart, each with its own tariff if needed
- **Expected production** from what Home Assistant already knows (irradiance sensor, solar forecast or weather), no extra cloud call
- 12 **sensors**, an `energy_hub_alert` **event** and **notifications** (through [Notify Hub](https://github.com/juju35/ha-notify-hub) if installed)
- A **sidebar badge** with the number of alerts
- **Demo mode** with a simulated installation and more than a year of history
- Available in 22 languages

## Supported integrations

<p align="center">
<a href="https://www.home-assistant.io/integrations/enphase_envoy"><img src="https://brands.home-assistant.io/enphase_envoy/icon.png" alt="Enphase" height="40"></a>
<a href="https://github.com/wlcrs/huawei_solar"><img src="https://brands.home-assistant.io/huawei_solar/icon.png" alt="Huawei Solar" height="40"></a>
<a href="https://www.home-assistant.io/integrations/solaredge"><img src="https://brands.home-assistant.io/solaredge/icon.png" alt="SolarEdge" height="40"></a>
<a href="https://www.home-assistant.io/integrations/fronius"><img src="https://brands.home-assistant.io/fronius/icon.png" alt="Fronius" height="40"></a>
<a href="https://www.home-assistant.io/integrations/sma"><img src="https://brands.home-assistant.io/sma/icon.png" alt="SMA" height="40"></a>
<a href="https://www.home-assistant.io/integrations/powerwall"><img src="https://brands.home-assistant.io/powerwall/icon.png" alt="Tesla Powerwall" height="40"></a>
<a href="https://www.home-assistant.io/integrations/indevolt"><img src="https://brands.home-assistant.io/indevolt/icon.png" alt="Indevolt" height="40"></a>
<a href="https://www.home-assistant.io/integrations/victron_gx"><img src="https://brands.home-assistant.io/victron_gx/icon.png" alt="Victron" height="40"></a>
<a href="https://github.com/Phil-0805/hoymiles-home-assistant"><img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/hoymiles.png" alt="Hoymiles" height="40"></a>
<a href="https://www.home-assistant.io/integrations/forecast_solar"><img src="https://brands.home-assistant.io/forecast_solar/icon.png" alt="Forecast.Solar" height="40"></a>
</p>

Each integration below is detected automatically.

| Integration | Solar | Grid / home | Battery | Extra |
|---|---|---|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/enphase_envoy.png" alt="" width="16"> [Enphase Envoy](https://www.home-assistant.io/integrations/enphase_envoy) | ✓ | ✓ | ✓ | micro-inverters |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/huawei_solar.png" alt="" width="16"> [Huawei Solar](https://github.com/wlcrs/huawei_solar) | ✓ | ✓ | ✓ | strings, optimizers, battery modules |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/solaredge.png" alt="" width="16"> [SolarEdge](https://www.home-assistant.io/integrations/solaredge) | ✓ | ✓ | ✓ | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/solaredge.png" alt="" width="16"> [SolarEdge Modbus Multi](https://github.com/WillCodeForCats/solaredge-modbus-multi) | ✓ | ✓ | ✓ | battery health |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/fronius.png" alt="" width="16"> [Fronius](https://www.home-assistant.io/integrations/fronius) | ✓ | ✓ | ✓ | strings |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/sma.png" alt="" width="16"> [SMA Solar](https://www.home-assistant.io/integrations/sma) | ✓ | ✓ | ✓ | strings |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/solax.png" alt="" width="16"> [Solax Modbus](https://github.com/wills106/homeassistant-solax-modbus) (SolaX, Growatt, Sofar, Solis, AlphaESS, Qcells…) | ✓ | ✓ | ✓ | strings, battery health |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/solarman.png" alt="" width="16"> [Solarman](https://github.com/davidrapan/ha-solarman) (Deye, Sunsynk, Sol-Ark…) | ✓ | ✓ | ✓ | strings, battery modules |
| [FoxESS Modbus](https://github.com/nathanmarlor/foxess_modbus) (H1, H3, KH, AC…) | ✓ | ✓ | ✓ | strings, battery health |
| [Victron GX](https://www.home-assistant.io/integrations/victron_gx) | ✓ | ✓ | ✓ | MPPT trackers, battery health |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/tesla.png" alt="" width="16"> [Tesla Powerwall](https://www.home-assistant.io/integrations/powerwall) | ✓ | ✓ | ✓ | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/hoymiles.png" alt="" width="16"> [Hoymiles S-Miles Home](https://github.com/Phil-0805/hoymiles-home-assistant) (HiBattery…) | ✓ | ✓ | ✓ | micro-inverters |
| [OpenDTU / AhoyDTU](https://github.com/tbnobody/OpenDTU) (MQTT) | ✓ | | | micro-inverters |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/anker.png" alt="" width="16"> [Anker Solix](https://github.com/thomluther/ha-anker-solix) | ✓ | ✓ | ✓ | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/ecoflow.png" alt="" width="16"> [EcoFlow Cloud](https://github.com/tolwi/hassio-ecoflow-cloud) | ✓ | ✓ | ✓ | battery health |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/zendure.png" alt="" width="16"> [Zendure](https://github.com/Zendure/Zendure-HA) | ✓ | ✓ | ✓ | battery packs |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/marstek.png" alt="" width="16"> [Marstek Local API](https://github.com/jaapp/ha-marstek-local-api) | | ✓ | ✓ | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/beem.png" alt="" width="16"> [Beem Energy](https://github.com/CharlesP44/Beem_Energy) | ✓ | | ✓ | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/indevolt.png" alt="" width="16"> [Indevolt](https://www.home-assistant.io/integrations/indevolt) (also the [custom integration](https://github.com/INDEVOLT/homeassistant-indevolt)) | ✓ | ✓ | ✓ | strings |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/bms_ble.png" alt="" width="16"> [BLE Battery Management](https://github.com/patman15/BMS_BLE-HA) (JK, JBD, Daly…) | | | ✓ | **cells** |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/zha.png" alt="" width="16"> [ZLinky](https://www.home-assistant.io/integrations/zha) (ZHA) | | ✓ | | Linky meter |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/teleinfo.png" alt="" width="16"> [Teleinfo](https://www.home-assistant.io/integrations/teleinfo) | | ✓ | | Linky meter |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/tasmota.png" alt="" width="16"> [Denky D4](https://github.com/hallard/Denky-D4) ([Tasmota](https://www.home-assistant.io/integrations/tasmota) Teleinfo) | | ✓ | | Linky meter |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/forecast_solar.png" alt="" width="16"> [Forecast.Solar](https://www.home-assistant.io/integrations/forecast_solar) | forecast | | | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/solcast_solar.png" alt="" width="16"> [Solcast PV Forecast](https://github.com/BJReplay/ha-solcast-solar) | forecast | | | |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/tarif_edf.png" alt="" width="16"> [Tarif EDF](https://github.com/delphiki/hass-tarif-edf) | | tariff | | contract, price now, Tempo colour |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/rtetempo.png" alt="" width="16"> [RTE Tempo](https://github.com/hekmon/rtetempo) | | tariff | | Tempo colour |
| [EDF Zen Flex](https://github.com/AuroreVgn/edf-zen-flex) | | tariff | | eco / sobriety day |
| Any weather station with an irradiance sensor (<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/ecowitt.png" alt="" width="16"> [Ecowitt](https://www.home-assistant.io/integrations/ecowitt), <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/weatherflow.png" alt="" width="16"> [WeatherFlow](https://www.home-assistant.io/integrations/weatherflow)…) | irradiance | | | |
| Any <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/images/home_assistant.png" alt="" width="16"> [weather](https://www.home-assistant.io/integrations/weather) entity (Météo-France, Met.no, OpenWeatherMap…) | cloud cover | | | |

**Not in the list?** Anything set up in the **Energy dashboard** is picked up too, and anything else can be given in [YAML](#yaml). When a value is missing (battery health, cycles, kWp…), Energy Hub estimates it and marks it as estimated in the panel.

## Prerequisites

- Home Assistant 2024.12 or later
- A solar production sensor (or the demo mode)
- Recommended: the Energy dashboard set up, a grid meter, a solar forecast integration and the orientation of your panels (`planes:` in YAML)

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Add to the Marketplace](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-energy-hub&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Open **Settings → Marketplace → Add from link** (top right; this needs a GitHub account connected)
2. Add `https://github.com/juju35/ha-energy-hub` — Type: **Integration**
3. Open **Energy Hub** and click **Install**
4. Restart Home Assistant

The panel comes with the integration: there is no dashboard resource to add. After an update, restart Home Assistant and refresh the browser.

### Manual

Copy `custom_components/energy_hub/` to `/config/custom_components/energy_hub/`, then restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Configuration

### From the UI

**Settings → Devices & services → Add integration → Energy Hub**. There is nothing to fill in: the installation is detected. The options let you turn on the **demo mode** or hide the sidebar panel.

### YAML

YAML is **optional**: use it to complete or correct what was detected. It wins over the detection, except for what you save in the panel's **Settings** tab (the entity of each role, and the roof planes, strings and panels), which wins over YAML.

- Put the `energy_hub:` block in your `configuration.yaml` (or in a [package](https://www.home-assistant.io/docs/configuration/packages/)), never inside `custom_components/`.
- It is read **at startup only**: check the configuration, then **restart** Home Assistant.
- The **Settings** tab of the panel shows the YAML matching what was detected, ready to copy.
- Step by step: [Complete your setup](https://juju35.github.io/ha-energy-hub/complete-setup.html) in the user guide.

A good start, to get accurate expected production and losses:

```yaml
energy_hub:
  planes:                 # one per roof side
    - kwp: 3.28
      tilt: 30            # degrees from horizontal
      azimuth: 190        # degrees, 180 = south
  inverter_max_kw: 4.2    # inverter AC maximum (for clipping)
  tariff:
    import: 0.2016        # price per kWh bought
    export: 0.04          # price per kWh sold
  installation:           # for the payback
    cost: 9800
    commissioned: 2023-04-12
```

| Key | What it is for |
|---|---|
| `demo`, `show_panel` | Simulated installation; show or hide the panel |
| `planes` | Size and orientation of each roof side |
| `inverter_max_kw`, `export_limit_kw` | Inverter maximum and grid feed-in limit |
| `entities` | Replace a detected sensor (solar, grid, home, forecast, irradiance, export price) |
| `batteries` | Add or complete batteries (charge, power, capacity, health, cells…) |
| `consumers` | Large consumers shown apart, with their own price or meter |
| `panels`, `strings` | Panel or string inputs no profile finds |
| `ignore` | Entities never to read (double count, unused input…) |
| `tariff` | Prices, EDF contract (Base, HP/HC, Tempo, Zen…), offers to compare |
| `weather` | Weather entity used for cloud cover |
| `installation` | Cost, subsidy and date, for the payback |
| `notify` | Where alerts are sent |

<details>
<summary>Full example with every key</summary>

```yaml
energy_hub:
  demo: false                     # simulated installation, to try the panel
  show_panel: true
  planes:                         # one per roof side; drives the expected production and the losses
    - kwp: 3.28
      tilt: 30                    # degrees from horizontal
      azimuth: 190                # degrees, 180 = south
  inverter_max_kw: 4.2            # AC maximum: plateaus at this level are clipping
  export_limit_kw: 4.5            # grid feed-in limit: plateaus at this level are limitation
  entities:                       # override a detected role
    pv_power: sensor.inverter_input_power
    pv_energy: sensor.inverter_total_yield
    grid_power: sensor.linky_power          # positive when importing
    grid_import_energy: sensor.linky_index
    grid_export_energy: sensor.linky_injection
    load_power: sensor.home_power
    forecast_power: sensor.solcast_power_now
    forecast_energy_today: sensor.solcast_forecast_today
    irradiance: sensor.solar_radiation      # W/m², horizontal
    export_price: sensor.current_sell_price # live price per kWh sold (tariff.export is the fallback)
  batteries:                      # one key per battery, any brand
    house:
      name: House
      soc: sensor.battery_state_of_capacity
      power: sensor.battery_charge_discharge_power
      power_sign: charge_positive # or discharge_positive
      capacity_kwh: 15            # fixed capacity, or read from a sensor:
      # capacity: sensor.battery_capacity           # kWh, Wh or MWh
      # remaining_energy: sensor.battery_kwh_remaining   # capacity = energy left / charge
      reserve: 10                 # % kept, left out of the autonomy
      soh: sensor.battery_soh
      cycles: sensor.battery_cycles
      temperature: sensor.battery_temperature
      cells: sensor.jk_bms_cell_voltage_*   # cell voltage sensors (wildcard)
      cell_temperatures: sensor.jk_bms_cell_temperature_*
      cells_per_module: 16        # draws the cells as modules × cells
      coupling: dc                # dc (hybrid inverter) or ac; guessed by default
  consumers:                      # large consumers (the Energy dashboard's devices are detected)
    wallbox:
      name: EV charger
      power: sensor.wallbox_power           # or energy: sensor.wallbox_energy
      kind: ev_charger            # ev_charger, heat_pump, climate, water_heater, other
    heat_pump:
      name: Heat pump
      energy: sensor.heat_pump_energy
      import_price: 0.24          # its own price per kWh (default: the contract's)
      separate_meter: true        # on its own meter: no solar, outside the main contract
  panels:                         # panels / micro-inverter inputs no profile finds
    - name: TM 1
      power: sensor.solar_tm_l2000m_pv1_power
    - name: TM 2
      voltage: sensor.tm_pv2_voltage        # or voltage × current
      current: sensor.tm_pv2_current
      kwp: 0.5                    # optional
  strings:                        # string / MPPT inputs, same keys as panels
    - name: MPPT 1
      power: sensor.inverter_pv1_power
      count_in_total: true        # add it to the solar total when pv_power does not include it
  ignore:                         # entities never read
    - sensor.zendure_ac_input
  tariff:
    import: 0.2016                # price per kWh bought, when no contract is known
    export: 0.04                  # price per kWh sold, when no export_price entity is set
    currency: EUR
    contract: tempo               # base, hphc, tempo, zen_weekend, zen_weekend_hc, zen_flex
    kva: 9                        # subscribed power
    offpeak: "22:00-06:00"        # your off-peak hours, several ranges separated by commas
    price: sensor.tarif_actuel_tempo_9kva_ttc    # price now (detected with Tarif EDF)
    color: sensor.rte_tempo_couleur_actuelle     # Tempo colour or Zen Flex day (detected)
    offers:                       # change the built-in prices, or add an offer to compare
      zen_weekend:
        prices: {week: 0.2285, weekend: 0.1710}
      my_supplier:
        name: My supplier
        kind: hphc                # base, hphc, tempo, weekend, weekend_hphc, flex
        subscription: 190.32      # per year
        prices: {hp: 0.205, hc: 0.155}
  weather: weather.home           # default: the first weather entity
  installation:                   # for the payback
    cost: 9800
    subsidy: 1140
    commissioned: 2023-04-12
    inverter_replacement_cost: 1400
    inverter_lifetime_years: 12
  notify: notify.mobile_app_phone # default: Notify Hub when installed
```

</details>

Good to know:

- A YAML panel or string that reads the same sensor as a detected one just renames it; the others are added.
- An input that has never produced (nothing wired to it) is hidden until it does.
- If the YAML is invalid, the error shows in **Settings → System → Logs** (`Invalid config for 'energy_hub'`).

### Your own profiles

If your setup is not detected (template sensors, a home-made integration…), you can write your own detection profile in **`/config/energy_hub/profiles/`**, in the same format as the built-in ones (`custom_components/energy_hub/profiles/*.yaml`). These files survive updates. Example, `/config/energy_hub/profiles/tm_l2000m.yaml`:

```yaml
name: TM-L2000M
platform: template
units:
  power: ['^solar_tm_l2000m_(pv\d)_power$']   # regex on the entity id; the group names the panel
```

A profile that works for an integration is welcome as a pull request.

### Sensors

| Sensor | Unit |
|---|---|
| Self-consumption, Self-sufficiency, Performance index | % |
| Solar energy today, Production losses today, Clipping today | kWh |
| Specific yield today | kWh/kWp |
| Battery fleet charge | % |
| Battery fleet power (positive when charging) | kW |
| Battery autonomy | h |
| Savings today | currency |
| Alerts (count, list in the `alerts` attribute) | |

### Events

`energy_hub_alert` is fired once per alert and per day, with `kind` (`clipping`, `string_lagging`, `shading`, `soiling`, `cell_drift`, `battery_exchange`, `stale`), `severity` and the details.

The same alerts are sent as notifications in Home Assistant's language: to `notify:` when set, otherwise through [Notify Hub](https://github.com/juju35/ha-notify-hub) when installed. Nothing is sent in demo mode.

## Screenshots

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-overview.png" alt="overview" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-overview.png" alt="overview dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-overview-30d.png" alt="overview 30 days" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-overview-30d.png" alt="overview 30 days dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-production.png" alt="production" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-production.png" alt="production dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-batteries.png" alt="batteries" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-batteries.png" alt="batteries dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-cells.png" alt="cells" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-cells.png" alt="cells dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-losses.png" alt="losses" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-losses.png" alt="losses dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-finances.png" alt="finances" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-finances.png" alt="finances dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-settings.png" alt="settings" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-settings.png" alt="settings dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-settings-installation.png" alt="settings installation" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-settings-installation.png" alt="settings installation dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-settings-alerts.png" alt="settings alerts" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-settings-alerts.png" alt="settings alerts dark" width="480"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-settings-tariffs.png" alt="settings tariffs" width="480"> | <img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/dark-settings-tariffs.png" alt="settings tariffs dark" width="480"> |

## How it works

Every 30 seconds, Energy Hub reads your sensors, stores the readings locally (more than two years of history) and sends an updated view to the panel. Everything runs inside Home Assistant, with no cloud service.

| What | How |
|---|---|
| **Expected production** | Clear-sky model for each roof side, adjusted with the best source available: irradiance sensor, solar forecast, then weather cloud cover. The **performance index** compares measured and expected energy (IEC 61724-1). |
| **Clipping** | Production stuck at the inverter maximum while more was possible (PVAnalytics method). A plateau at the export limit counts as **limitation**. |
| **Soiling** | Slow drop of the performance index, reset by rain or cleaning (RdTools method). Needs 90 days. |
| **Degradation** | Year-on-year comparison (Jordan et al.). Needs two years. |
| **Shading** | A panel that produces less than the others at the same time on clear days, again and again. Needs 10 clear days. |
| **Mismatch** | A string or panel below 90 % of its peers for 3 days. |
| **Batteries** | Charge and autonomy of the whole fleet, health measured over large charges, cycles, efficiency, and how far the cells drift apart. |
| **Large consumers** | They get their share of solar at each moment; on a separate meter, none, and their energy is priced at their own tariff. |
| **Offer comparator** | A year of grid usage, per half hour, priced under each offer (off-peak hours, weekends, Tempo days…). EDF prices are built in and updated by release. |
| **Payback** | Self-consumed energy at the price you would have paid, plus exported energy at its selling price, projected with price rise, panel ageing and one inverter replacement. |

## Development

The panel source is split into ES modules under `src/energy-hub-panel/`, assembled by `npm run build` into `custom_components/energy_hub/frontend/energy-hub-panel.js` (not committed): build before the tests and the screenshots. A new module must be listed in `src/energy-hub-panel/index.js`.

```bash
npm ci && npm run build          # assembles the panel from src/
pip install -r requirements_test.txt && pytest
node --test test/*.test.mjs
python scripts/screenshots.py --refresh-fixture   # after a change of the demo or the snapshot (needs Home Assistant)
pip install playwright==1.64.1 pillow && playwright install chromium
python scripts/screenshots.py   # renders every tab, light and dark, into screenshots/
```

### Releasing

1. Bump the version in `custom_components/energy_hub/manifest.json`, `VERSION` in `const.py` and `ENERGY_HUB_PANEL_VERSION` in `src/energy-hub-panel/core.js`
2. Add a `## <version>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-energy-hub/blob/main/CHANGELOG.md)
3. Merge a `feat` or `fix` to `main`: the **Release** workflow creates the tag and the GitHub release

## Translations

The integration and the panel follow the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| English | `en` |
| Français | `fr` |
| Deutsch | `de` |
| Español | `es` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Српски | `sr` |
| Srpski (latinica) | `sr-Latn` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Brazilian Portuguese (`pt-BR`) uses the European Portuguese texts.

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-energy-hub/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
