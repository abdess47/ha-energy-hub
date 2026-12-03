---
title: Alerts and notifications
nav_order: 6
icon: mdiBellOutline
subtitle: Be told when something goes wrong, once a day at most
---

# Alerts and notifications
{: .no_toc }

1. TOC
{:toc}

## The alerts

Energy Hub watches your installation and raises an alert when:

| Alert | When |
|---|---|
| **Clipping** | more than 0.3 kWh clipped by the inverter in the day |
| **String or panel lagging** | a string or panel under 90 % of its peers for 3 days |
| **Recurring shading** | the same dip on 10 clear days or more |
| **Soiling** | more than 3 % of the production lost to dirt: a cleaning may pay |
| **Cell drift** | a battery cell will reach a 50 mV spread within 14 days |
| **Battery to battery** | more than 0.1 kW sent from one battery into another |
| **Source not updating** | an entity in use is unavailable |

Alerts show in the **Overview** tab and as a number on the **Energy** entry of the sidebar (red when one is an error). The rules are listed in **Settings → Alerts**.

<img src="https://raw.githubusercontent.com/juju35/ha-energy-hub/main/screenshots/light-settings-alerts.png" alt="Settings, Alerts sub-tab" width="760">

## Notifications

Each alert is sent **once a day at most**, in the language of Home Assistant. Nothing is sent in demo mode.

- **With [Notify Hub](https://github.com/juju35/ha-notify-hub)** installed, alerts go through it by default: its rules decide who receives them and when.
- **Otherwise**, give a target in YAML, for example your phone with the Home Assistant app:

```yaml
energy_hub:
  notify: notify.mobile_app_my_phone
```

A notify entity works too (`notify.send_message` is used).

## Use alerts in your automations

Every alert also fires an `energy_hub_alert` event, with `kind` (`clipping`, `string_lagging`, `shading`, `soiling`, `cell_drift`, `battery_exchange`, `stale`) and `severity`. For example, to flash a light on a cell drift:

```yaml
automation:
  - alias: Battery cell drift
    triggers:
      - trigger: event
        event_type: energy_hub_alert
        event_data:
          kind: cell_drift
    actions:
      - action: light.turn_on
        target:
          entity_id: light.garage
        data:
          flash: long
```

## Sensors

Energy Hub creates 12 sensors you can use in your own dashboards and automations: self-consumption, self-sufficiency, performance index, solar energy today, specific yield, losses, clipping, battery fleet charge and power, autonomy, savings today and the number of alerts (the list is in the `alerts` attribute).
