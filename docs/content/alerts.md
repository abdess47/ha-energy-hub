---
title: Alerts and notifications
order: 6
icon: mdiBellOutline
subtitle: Be told when something goes wrong, once a day at most
---

> [!SUMMARY]
> Energy Hub tells you when something is wrong with your installation — a panel lagging, the inverter capping, dirt on the panels, a battery cell drifting, a sensor that stopped — **once a day at most**. Alerts show in the panel; to get them on your phone, give a notify target.

## The alerts

Energy Hub watches your installation and raises an alert when:

| Alert | When | Example |
|---|---|---|
| **Clipping** | more than 0.3 kWh clipped by the inverter in the day | A sunny May day: the production stays flat at the inverter maximum from 12:00 to 14:00 |
| **String or panel lagging** | a string or panel under 90 % of its peers for 3 days | A panel always paler than its neighbours: a dead leaf, a loose connector |
| **Recurring shading** | the same dip on 10 clear days or more | Every morning at 9:00, the tree in the garden shades two panels |
| **Soiling** | more than 3 % of the production lost to dirt: a cleaning may pay | After a dry spring with pollen, the production slowly drifts down |
| **Cell drift** | a battery cell will reach a 50 mV spread within 14 days | One cell of the garage battery lags behind the others |
| **Battery to battery** | more than 0.1 kW sent from one battery into another | Two batteries of different brands charging each other at night |
| **Source not updating** | an entity in use is unavailable | The inverter's Wi-Fi dropped: its sensors are unavailable |

Alerts show in the **Overview** tab and as a number on the **Energy** entry of the sidebar (red when one is an error). The rules are listed in **Settings → Alerts**.

![Settings, Alerts sub-tab](shot:settings-alerts|760)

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
