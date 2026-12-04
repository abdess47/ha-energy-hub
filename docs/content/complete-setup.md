---
title: Complete your setup
order: 4
icon: mdiTuneVariant
subtitle: The details that make the figures accurate
---

Energy Hub works as soon as it finds a solar sensor. A few details make its figures much more accurate. They are listed here **from the most useful to the least**: stop whenever you like.

> [!SUMMARY]
> Energy Hub already works. Each step below makes its figures more accurate — the roof first, then the inverter, the tariff and the installation cost. Do the first one or two, stop whenever you like.

## Panel or YAML?

| What | In the panel | In YAML |
|---|:---:|:---:|
| Sensor used for each role | ✓ **Settings → Sources → Entities** | ✓ `entities:` |
| Roof planes, strings, panels | ✓ **Settings → Sources** | ✓ `planes:`, `strings:`, `panels:` |
| Inverter maximum, export limit | | ✓ |
| Tariff and contract | | ✓ `tariff:` |
| Installation cost (payback) | | ✓ `installation:` |
| Batteries (when not detected) | | ✓ `batteries:` |
| Large consumers (when not in the Energy dashboard) | | ✓ `consumers:` |
| Notification target | | ✓ `notify:` |

What you save **in the panel** wins over YAML. To go back to YAML (or to the detection), empty the field or the list in the panel and save.

### Where to write the YAML

1. Open your `configuration.yaml` (in `/config/`, with the File editor or Studio Code Server add-on, for example).
2. Add an `energy_hub:` block at the top level, next to `default_config:`. Only write the keys you need.
3. Go to **Developer tools → YAML → Check configuration**.
4. **Restart** Home Assistant. Reloading is not enough: the block is read at startup only.

Once it is read, **Settings → YAML** in the panel shows *configuration.yaml in use*.

> [!TIP]
> **Settings → YAML** shows the YAML matching what Energy Hub detected. Click **Copy YAML**, paste it into `configuration.yaml` and adjust: you start from something that already works.

## 1. Your roof planes

**Why**: Energy Hub compares what your panels produce with what they *could* produce in the sun. Without the size and orientation of your panels, it guesses the size from the production peaks and the expected production stays rough.

**In the panel**: **Settings → Sources → Roof planes → Add a plane**, give its **kWp**, **tilt** and **azimuth**, then save.

**In YAML**:

```yaml
energy_hub:
  planes:
    - kwp: 3.28      # total power of the panels on this side, in kWp
      tilt: 30       # angle from horizontal, in degrees (0 = flat)
      azimuth: 190   # direction, in degrees: 90 = east, 180 = south, 270 = west
```

One entry per side of the roof. **kWp** is on your installation invoice (number of panels × power of one panel, e.g. 8 × 410 W = 3.28 kWp).

## 2. Your inverter maximum

**Why**: when the panels could give more than the inverter accepts, the production stays flat at its maximum: this is **clipping**, counted as a loss. Energy Hub needs that maximum to spot it. Some integrations give it (see the Sources list); otherwise:

```yaml
energy_hub:
  inverter_max_kw: 4.2    # maximum AC power of the inverter, in kW (datasheet)
  export_limit_kw: 4.5    # only if your grid connection limits what you can sell
```

## 3. Your tariff

**Why**: savings, the bill with and without solar and the offer comparator all depend on your prices.

- **In France with EDF**: install the [Tarif EDF](https://github.com/delphiki/hass-tarif-edf) integration. Energy Hub reads your contract, subscribed power and the price of the kWh by itself. Add [RTE Tempo](https://github.com/hekmon/rtetempo) for Tempo.
- **Otherwise**, give your prices:

```yaml
energy_hub:
  tariff:
    import: 0.2016     # price of a kWh you buy
    export: 0.04       # price of a kWh you sell
    currency: EUR
```

For an EDF contract without Tarif EDF, add `contract:` (`base`, `hphc`, `tempo`, `zen_weekend`, `zen_weekend_hc` or `zen_flex`), `kva:` and, for off-peak hours, `offpeak: "22:00-06:00"`. Your current settings show in **Settings → Tariffs**.

![Settings, Tariffs sub-tab](shot:settings-tariffs|720)

## 4. Your installation cost

**Why**: the **Finances** tab needs it to tell you how much is paid back and when the installation will have paid for itself.

```yaml
energy_hub:
  installation:
    cost: 9800                 # what you paid
    subsidy: 1140              # grants received, if any
    commissioned: 2023-04-12   # date the panels were switched on
```

With **two solar systems** (for example a Huawei FusionSolar and an Indevolt), give each one its own cost; they are summed into the payback:

```yaml
energy_hub:
  installation:
    systems:
      FusionSolarPlus:
        cost: 6000
        subsidy: 0
        commissioned: 2024-01-01
      Indevolt:
        cost: 3000
        subsidy: 0
        commissioned: 2024-01-01
```

## Batteries

Most hybrid inverters and solar batteries are detected with their battery. If yours is not, or if its **capacity** is unknown (the Suggestions box tells you), declare it:

```yaml
energy_hub:
  batteries:
    house:                                   # any name you like
      soc: sensor.battery_state_of_charge    # charge, in %
      power: sensor.battery_power            # charge / discharge power
      power_sign: charge_positive            # or discharge_positive, depending on your sensor
      capacity_kwh: 10                       # usable capacity
```

To see the **cells**, add a BMS integration such as [BLE Battery Management](https://github.com/patman15/BMS_BLE-HA) and follow the suggestion to attach it, or add `cells: sensor.my_bms_cell_voltage_*`. All battery keys are in the [README](https://github.com/juju35/ha-energy-hub#yaml).

## Large consumers

An EV charger, a heat pump or a water heater can be shown apart, with its share of solar and its cost. Those added to the Energy dashboard as **individual devices** are picked up automatically. Others:

```yaml
energy_hub:
  consumers:
    wallbox:
      name: EV charger
      power: sensor.wallbox_power   # or energy: sensor.wallbox_energy
      kind: ev_charger              # ev_charger, heat_pump, climate, water_heater, other
```

If it has **its own meter and contract**, add `separate_meter: true` and its price with `import_price:`.

## Strings and panels

With micro-inverters or optimizers, Energy Hub usually finds each panel and draws its yield on a roof drawing. If a string or a panel is missing (template sensors, an unusual integration), add it in **Settings → Sources → Panels & strings → Add a line**, or in YAML with `strings:` / `panels:`.

Strings and panels detected from **two integrations** are grouped by their **system** (the source integration's name) in the Production tab. To move one under another system, set `system:` on it:

```yaml
energy_hub:
  panels:
    - name: Roof panel
      power: sensor.roof_panel_power
      system: FusionSolarPlus
```

An input with nothing wired to it (an unused MPPT input) is hidden as long as it has never produced. To leave out an entity for good, click **Remove** next to it, or list it under `ignore:`.

## My installation is not detected at all

1. Add your solar production to the [Energy dashboard](https://www.home-assistant.io/docs/energy/solar-panels/) (**Settings → Dashboards → Energy**): Energy Hub reads it from there.
2. Or choose the sensors yourself in **Settings → Sources → Entities**.
3. Or write your own detection profile: see [Your own profiles](https://github.com/juju35/ha-energy-hub#your-own-profiles) in the README.

Next: [learn to read the panel](panel-tour.md).
