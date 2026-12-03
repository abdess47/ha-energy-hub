---
title: Troubleshooting
order: 8
icon: mdiLifebuoy
subtitle: The usual questions, and how to fix what looks wrong
---

> [!SUMMARY]
> Most surprises come from a sensor read the wrong way (grid or battery sign), a value counted twice, or a browser that still shows the old version. Below, the usual questions and how to fix them.

## The Energy entry is not in the sidebar

- Check that the integration is added in **Settings → Devices & services**.
- Check that the panel is not hidden: **Energy Hub → Configure → Show the panel in the sidebar** (or `show_panel:` in YAML).
- After an update, **refresh the browser** (on the mobile app, close and reopen it).

## The panel is empty or says "missing" everywhere

Energy Hub found no solar sensor. Either add your production to the Energy dashboard, or pick it in **Settings → Sources → Entities**. See [My installation is not detected at all](complete-setup.md#my-installation-is-not-detected-at-all).

## Import and export are swapped

The grid power must be **positive when you buy** and negative when you sell. Some meters do the opposite. Create a [template sensor](https://www.home-assistant.io/integrations/template/) that inverts the sign, then select it as **Grid power** in **Settings → Sources → Entities**:

```yaml
template:
  - sensor:
      - name: Grid power (signed)
        unit_of_measurement: W
        device_class: power
        state_class: measurement
        state: "{{ -(states('sensor.my_meter_power') | float(0)) }}"
```

## A battery charges when it discharges

Its power sensor uses the other sign. Declare the battery in YAML with `power_sign: discharge_positive` (see [Batteries](complete-setup.md#batteries)).

## The production is counted twice

It happens when the inverter total and each of its inputs are both read. Energy Hub excludes the obvious double counts (they show in **Settings → Sources → Excluded**). For the others, click **Remove** next to the extra string or panel in **Settings → Sources**, or list the entity under `ignore:` in YAML.

## My YAML is not taken into account

1. The `energy_hub:` block must be in `configuration.yaml` (or a package), never in `custom_components/`.
2. It is read **at startup only**: restart Home Assistant after each change.
3. An invalid block is reported in **Settings → System → Logs** (`Invalid config for 'energy_hub'`).
4. What you saved **in the panel** (entities, roof planes, strings, panels) wins over YAML: empty it in the panel to let the YAML speak.

## A value says "estimated"

The integration does not give it (battery health, cycles, kWp…), so Energy Hub computes it. It becomes more precise with time. Give the real value in YAML if you know it (for example `capacity_kwh:` for a battery, `planes:` for the kWp).

## How long before I see everything?

| What | Needs |
|---|---|
| Energy flow, today's results | right away |
| String or panel lagging | 3 days |
| Recurring shading | 10 clear days |
| Offer comparator | 14 days of grid readings |
| Soiling | 90 days |
| Degradation | 2 years |

## The figures look wrong after an update

Restart Home Assistant **and** refresh the browser: the panel and the integration must have the same version.

## Something else

- Download the diagnostics (**Settings → Devices & services → Energy Hub → ⋮ → Download diagnostics**): they contain your detected installation only, no location and no history.
- Open an [issue](https://github.com/juju35/ha-energy-hub/issues/new?template=bug_report.md) with the diagnostics attached.
- Your device works well? [Validate its profile](https://github.com/juju35/ha-energy-hub/issues/new?template=profile_validation.md).
