---
title: Reading the panel
nav_order: 5
icon: mdiViewDashboardOutline
subtitle: What each tab tells you, and what to look at first
---

# Reading the panel
{: .no_toc }

1. TOC
{:toc}

## The banner

The illustrated banner at the top follows the sun, your battery level and the alerts. Its chips sum up the moment: what you produce, the battery charge and the number of alerts. During the day, the line under the title gives the self-consumption; at night, the home's power and the battery autonomy. When you scroll, the banner folds into a compact bar with the tabs as round icons.

## Overview

The tab to open every day.

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-overview.png" alt="Overview tab" width="760">

- **Energy flow**: where the power goes right now between **Solar**, **Home**, **Battery** and **Grid**, with the energy of the day under each one. Large consumers (EV charger, heat pump…) hang under the home.
- **The day's results**, compared with yesterday:
  - **Self-consumption**: the share of your production you used yourself;
  - **Self-sufficiency**: the share of your consumption covered by solar;
  - **Saved**: what solar saved you today;
  - **Losses**: the energy the panels could have produced but didn't.
- **Production chart**: switch between **Today**, **7 d**, **30 d** and **12 mo**. Hover the curve for details. You see the production, the forecast (dashed), the consumption (large consumers stacked under it), the battery %, power bought and sold, and the clipping (hatched) above the inverter maximum line.
- **Alerts**: what needs your attention, if anything.

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-overview-30d.png" alt="Overview tab, 30 days" width="760">

## Production

Are your panels doing their job?

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-production.png" alt="Production tab" width="760">

- **Specific yield**: the kWh produced per kWp installed. It lets you compare days, months and installations of different sizes.
- **Performance index**: what you produced against what the weather allowed. Around 100 % is normal; a lasting drop deserves a look.
- **Roof · yield per panel** (micro-inverters and optimizers): each panel as a percentage of the best one today. A panel always paler than its neighbours is probably shaded, dirty or faulty.
- **Strings**: the inputs of your inverter compared with each other.
- **12 months**: each month against the expected production (line).

## Batteries

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-batteries.png" alt="Batteries tab" width="760">

- **Fleet**: all your batteries together, whatever the brand: charge, net power, **autonomy** (how long they last at the current consumption, reserves kept) and the **internal exchange** (one battery charging another: energy lost for nothing, to avoid).
- **Each battery**: level, **state of health** over 3 years, charge of the day, cycles, round-trip efficiency, temperature. A value marked **estimated** is computed by Energy Hub because the battery does not report it.
- **Cells** (with a BMS): a map of modules × cells. A cell that **drifts** away from the others is flagged, with the days left before the spread reaches the threshold (50 mV). *Follows the other cells: nothing to do* is the message you want.

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-cells.png" alt="Battery cells" width="760">

## Losses

Where the production you didn't get went.

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-losses.png" alt="Losses tab" width="760">

- **From potential to produced**: a cascade from what the sun allowed down to what you got, step by step.
- **Clipping · 30 days × hour**: when the inverter capped the production. A few hours on sunny spring days are normal; every day means an undersized inverter.
- **Causes · this month**: clipping, shading, soiling, export limit, unavailability.
- **Events**: each problem found, with its status: **Recurring**, **To watch** or **Resolved**.

**Soiling** and **degradation** show *learning* until there is enough history (90 days and two years).

## Finances

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-finances.png" alt="Finances tab" width="760">

- **Paid back**: the share of the net cost (cost minus subsidy) already earned back, and the **break-even** date. Move the **price rise** slider to see how it changes.
- **Gains calendar** and **gains per month**, and **where the gains come from**: direct self-consumption, energy restored by the battery, feed-in.
- **Bill with and without solar**: what you pay against what you would pay.
- **Offer comparator** (France, EDF): replays your real grid usage under each offer and tells you whether another one would cost less. It needs 14 days of grid readings.

{: .note }
The Finances tab needs your [installation cost](complete-setup.html#4-your-installation-cost) and [tariff](complete-setup.html#3-your-tariff).

## Settings

What Energy Hub detected and what you can change: see [Check what was detected](check-detection.html) and [Alerts and notifications](alerts.html).
