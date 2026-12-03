---
title: Check what was detected
order: 3
icon: mdiMagnify
subtitle: Three minutes to check what Energy Hub found
---

Energy Hub guesses your installation. Take three minutes to check its guesses: everything else depends on them.

> [!SUMMARY]
> Energy Hub guesses your installation by itself. Open **Energy → Settings**, glance at the checks and the suggestions, and fix a sensor if one is wrong. Three minutes, once.

## Open the Settings tab

Open **Energy → Settings**. It has five sub-tabs: **Sources**, **Installation**, **Tariffs**, **Alerts** and **YAML**.

![Settings, Sources sub-tab](shot:settings|720)

## Look at the configuration checks

Go to **Settings → Installation**. The **Configuration** box lists six checks:

| Check | If it says *missing* |
|---|---|
| **Production detected** | No solar sensor found: [choose it yourself](#fix-a-wrong-or-missing-sensor) |
| **Grid meter** | Imports and exports are computed or missing: add your meter's sensors |
| **Batteries** | Normal if you have none; otherwise see [Batteries](complete-setup.md#batteries) |
| **Forecast** | Expected production relies on weather or clear sky: add a forecast integration if you like |
| **Panel orientation** | Expected production and losses are rough: [give your roof planes](complete-setup.md#1-your-roof-planes) |
| **Tariff and installation cost** | Savings and payback use default prices: [give yours](complete-setup.md#3-your-tariff) |

![Settings, Installation sub-tab](shot:settings-installation|720)

The **DC / AC layout** above draws your installation as Energy Hub understands it. Click an element (inverter, battery, meter…) to see which entities it reads.

## Read the Sources list

In **Settings → Sources**, the **Sources** box lists every integration found, grouped by role (production, storage, grid meter, forecast, weather, tariff). Next to each one, what it brings:

- ✓ **provided**: read from the integration;
- ƒ **estimated by the hub**: computed by Energy Hub because the integration does not give it (battery health, cycles, kWp…);
- – **not available**.

A **beta** tag means the detection profile has not yet been confirmed on a real installation. If yours works, please [say so](https://github.com/juju35/ha-energy-hub/issues/new?template=profile_validation.md): it helps everyone.

## Follow the suggestions

The **Suggestions** box, when it shows, tells you what would improve the results the most: give the panels' orientation, give a battery's capacity, add a forecast, attach a battery management system (BMS) to a battery to see its cells…

## Check data quality

The **Data quality · 24 h** box shows, for each sensor used, the last 24 hours: green when a value was read, red when it was missing. Lots of red means the source integration drops out; Energy Hub raises a **Source not updating** alert when an entity in use becomes unavailable.

## Fix a wrong or missing sensor

> [!EXAMPLE]
> You have two inverters, one on the house and one on the garage. Energy Hub only found the first one: in **Solar power**, add the garage inverter's sensor after the first, separated by a comma. The two are added up and the panel shows your whole production.

In **Settings → Sources → Entities**, each role (solar power, grid power, home power, forecast…) shows the entity used. To change one:

1. Pick another entity in the field. You can give several, separated by commas: for **solar power** they are **added up** (two inverters, for example); for the other roles, the first one that answers is used.
2. Click **Save**. Energy Hub reloads in a few seconds.

Leave a field empty to go back to the automatic detection.

> [!WARNING]
> **Grid power** must be **positive when you buy** from the grid and negative when you sell. If your meter does the opposite, imports and exports will be swapped: see [Troubleshooting](troubleshooting.md#import-and-export-are-swapped).

## Excluded entities

The **Excluded** box lists entities Energy Hub chose not to read, with the reason: *ignored* (by you) or *already counted by the inverter* (to avoid counting the same energy twice).

Next step: [complete your setup](complete-setup.md).
