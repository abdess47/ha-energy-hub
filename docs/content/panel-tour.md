---
title: Reading the panel
order: 5
icon: mdiViewDashboardOutline
subtitle: What each tab tells you, and what to look at first
---

> [!SUMMARY]
> Open **Overview** every day: what's happening now and today's results. The other tabs answer one question each — *are my panels working well?* (Production), *how are my batteries?* (Batteries), *what did I lose?* (Losses), *what does it save me?* (Finances).

## The banner

The illustrated banner at the top follows the sun, your battery level and the alerts. Its chips sum up the moment: what you produce, the battery charge and the number of alerts. During the day, the line under the title gives the self-consumption; at night, the home's power and the battery autonomy. When you scroll, the banner folds into a compact bar with the tabs as round icons.

## Overview

The tab to open every day.

![Overview tab](shot:overview|760)

- **Energy flow**: where the power goes right now between **Solar**, **Home**, **Battery** and **Grid**, with the energy of the day under each one. Large consumers (EV charger, heat pump…) hang under the home.
- **The day's results**, compared with yesterday:
  - **Self-consumption**: the share of your production you used yourself;
  - **Self-sufficiency**: the share of your consumption covered by solar;
  - **Saved**: what solar saved you today;
  - **Losses**: the energy the panels could have produced but didn't.
> [!EXAMPLE]
> Today your panels produced **20 kWh** and your home used **15 kWh**. You used **12 kWh** of your solar directly or through the battery, and sold the other 8. Your **self-consumption** is 12 ÷ 20 = **60 %** (the share of your production you used). Your **self-sufficiency** is 12 ÷ 15 = **80 %** (the share of your needs covered by the sun); the last 3 kWh came from the grid.

- **Production chart**: switch between **Today**, **7 d**, **30 d** and **12 mo**. Hover the curve for details. You see the production, the forecast (dashed), the consumption (large consumers stacked under it), the battery %, power bought and sold, and the clipping (hatched) above the inverter maximum line.
- **Alerts**: what needs your attention, if anything.

![Overview tab, 30 days](shot:overview-30d|760)

## Production

Are your panels doing their job?

![Production tab](shot:production|760)

- **Specific yield**: the kWh produced per kWp installed. It lets you compare days, months and installations of different sizes.
- **Performance index**: what you produced against what the weather allowed. Around 100 % is normal; a lasting drop deserves a look.
- **Roof · yield per panel** (micro-inverters and optimizers): each panel as a percentage of the best one today. A panel always paler than its neighbours is probably shaded, dirty or faulty.
- **Strings**: the inputs of your inverter compared with each other.
- **12 months**: each month against the expected production (line).

> [!EXAMPLE]
> Your 3 kWp installation produced 12 kWh today: a **specific yield** of 4 kWh/kWp. Your neighbour's 6 kWp produced 24 kWh: also 4 kWh/kWp. Same result — your panels work as well as theirs, even if they have twice as many.

## Batteries

![Batteries tab](shot:batteries|760)

- **Fleet**: all your batteries together, whatever the brand: charge, net power, **autonomy** (how long they last at the current consumption, reserves kept) and the **internal exchange** (one battery charging another: energy lost for nothing, to avoid).
- **Each battery**: level, **state of health** over 3 years, charge of the day, cycles, round-trip efficiency, temperature. A value marked **estimated** is computed by Energy Hub because the battery does not report it.
- **Cells** (with a BMS): a map of modules × cells. A cell that **drifts** away from the others is flagged, with the days left before the spread reaches the threshold (50 mV). *Follows the other cells: nothing to do* is the message you want.

![Battery cells](shot:cells|760)

## Losses

Where the production you didn't get went.

![Losses tab](shot:losses|760)

- **From potential to produced**: a cascade from what the sun allowed down to what you got, step by step.
> [!EXAMPLE]
> On a clear day, the sun allowed 22 kWh. 1 kWh was lost because the inverter was capped at noon (clipping), 0.5 kWh to the chimney's shadow in the morning (shading): you got 20.5 kWh. The cascade shows these steps one after the other.

- **Clipping · 30 days × hour**: when the inverter capped the production. A few hours on sunny spring days are normal; every day means an undersized inverter.
- **Causes · this month**: clipping, shading, soiling, export limit, unavailability.
- **Events**: each problem found, with its status: **Recurring**, **To watch** or **Resolved**.

**Soiling** and **degradation** show *learning* until there is enough history (90 days and two years).

## Finances

![Finances tab](shot:finances|760)

- **Paid back**: the share of the net cost (cost minus subsidy) already earned back, and the **break-even** date. Move the **price rise** slider to see how it changes.
- **Gains calendar** and **gains per month**, and **where the gains come from**: direct self-consumption, energy restored by the battery, feed-in.
- **Bill with and without solar**: what you pay against what you would pay.
- **Offer comparator** (France, EDF): replays your real grid usage under each offer and tells you whether another one would cost less. It needs 14 days of grid readings.

> [!NOTE]
> The Finances tab needs your [installation cost](complete-setup.md#4-your-installation-cost) and [tariff](complete-setup.md#3-your-tariff).

## Settings

What Energy Hub detected and what you can change: see [Check what was detected](check-detection.md) and [Alerts and notifications](alerts.md).
