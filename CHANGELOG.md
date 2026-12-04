# Changelog

## 1.16.0 - 2026-12-04

### Features
- **Systems**: strings and panels are grouped by their source system (e.g. FusionSolarPlus and Indevolt), so two arrays stay apart in the Production tab; a system can be set by hand in YAML (`system:` on a string or panel).
- **Cost per system**: the installation cost can be declared per system (`installation.systems:`), summed into the payback.

### Fixes
- **FusionSolarPlus**: the two MPPT inputs (`pv_1_input_*`, `pv_2_input_*`) and the optimizers (`optimizer_*_output_power`) are now detected as strings and panels; the grid import/export energies map to the plant's `imported_grid_energy` and `pv_feed_in_energy`.
- **Two arrays added up**: a second solar integration's `pv_power` is no longer dropped when a first one already fills the role — the coordinator sums the two.

## 1.15.0 - 2026-12-03

### Features
- **Energy dashboard batteries, Home Assistant 2026.12**: their state of charge (`stat_soc`), name and usable capacity — a figure in kWh or a capacity sensor (`entity_capacity`) — are taken from the dashboard when it gives them, instead of being guessed.

### Fixes
- A battery of the Energy dashboard measured **per direction** (from the grid, from solar, to the home, to the grid — new in Home Assistant 2026.12) with no total energies no longer stops the detection: its energies are read per direction.

## 1.14.4 - 2026-12-03

### Maintenance
- New step-by-step [user guide](https://juju35.github.io/ha-energy-hub/), linked at the top of the README (#61): getting started, checking the detection, completing the setup, reading the panel, alerts, troubleshooting and a glossary.
- README: what you save in the panel's Settings tab (entity of each role, roof planes, strings, panels) wins over YAML, as it always did — the README said the opposite.

## 1.14.3 - 2026-12-03

### Maintenance
- README rewritten in plainer words: the panel's tabs at a glance, a minimal YAML example with a table of every key (the full example folded), and how it works in one table (#59).

## 1.14.2 - 2026-12-02

### Fixes
- Overview: the production chart now draws the grid (#57) — the power bought and sold today as two lines (solid grey for import, distinct from the dashed forecast, blue for export; also in the hover tooltip), and the energy bought and sold per day or month on the 7 d / 30 d / 12 m views. The import includes the large consumers on a separate meter, as the day's total does.
- Overview: the grid's energy of the day in the energy flow reads `← 29 kWh · → 0 kWh`, each with its unit and named in a tooltip (grid import / export); the arrows follow the drawing, where imported energy flows left to the home and exported energy right to the grid, instead of the ambiguous ↓ / ↑ (#57).

## 1.14.1 - 2026-12-02

### Fixes
- Settings → Sources: only the strings and panels you declared are listed as rows and counted; what the profile reads on its own (the MPPT inputs of a hybrid inverter, its PV inputs) is listed apart, below the rows, so a plant with two strings no longer comes back with four. Those units keep their Remove button, which adds their entities to the `ignore` list kept in the options (#41).
- Settings → Sources: the rows the tab shows save back exactly as shown — a unit whose power sensor was never set (or wired as voltage × current instead), and the read-only `declared` / `detected` flags the tab gets with each unit, no longer make the save fail and throw away what was typed (#51).

## 1.14.0 - 2026-12-01

### Features
- Overview: the energy flow gives the energy of the day next to each live power (#54): produced by the solar, consumed by the home, bought and sold on the grid (↓ / ↑), and drawn by each large consumer on a smaller line under its power.

## 1.13.6 - 2026-12-01

### Fixes
- Settings → Sources: a peak power typed in Wp in the kWp field of a string, a panel or a plane (5955 for 5.955 kWp) made the save fail; a value above 1000 is now read as Wp and saved in kWp, in the Settings tab as in YAML (#51).
- Settings: when a save fails, its reason shows next to the button instead of only in a tooltip, out of sight on a touch screen (#51).

## 1.13.5 - 2026-12-01

### Fixes
- Batteries: a `soh:` sensor that does not read a state of health (a capacity in Wh — 10240 for a 10.24 kWh BYD — or any value in an energy or charge unit, or above 110 %) is left out, and the health falls back to the estimate instead of showing 10240 %. A fraction (0.97) is read as 97 %. Days already recorded with such a value are left out of the 3-year curve (#47).
- Settings → Sources: an empty "Strings" or "Panels" list now says to add a row and save, instead of sending to the page it is on (#46).

## 1.13.4 - 2026-12-01

### Fixes
- Batteries: the estimated state of health pairs the energy charged with the charge it gained over the same intervals, instead of the day's lowest and highest charge, which often belong to different charges (full at midnight, empty at dawn, half charged by noon read as a worn battery). It is no longer estimated against an assumed capacity either, only against a known one (#47).
- Batteries: a battery declared in YAML takes the integration behind its `soc` / `power` sensors instead of showing as "yaml", so a hybrid inverter's battery is DC-coupled again; a new `coupling: dc | ac` key sets it by hand (#47).

## 1.13.3 - 2026-12-01

### Fixes
- Settings → Sources: a string or a panel filled in without a name is no longer dropped when saving (what was typed was lost): it is saved as "String n" / "Panel n", to rename at will. A capacity typed with a decimal comma (1,5) is read too (#46).
- Settings → Sources: the Save button pressed right after typing in a field (Safari does not focus buttons) is no longer replaced by a refresh of the panel before its click lands (#46).

## 1.13.2 - 2026-11-30

### Fixes
- Settings → Sources: removing a string or a panel the profile detected (an unused MPPT input…), renamed or edited since or not, now sticks — its entities join an `ignore` list kept in the options instead of coming back at the next detection. Declaring a unit again with one of those entities takes it back out of the list (#41).

## 1.13.1 - 2026-11-29

### Fixes
- Contrast: the panel's cards stand out from the page with a deeper soft shadow (raised cards with a thin edge in a dark theme) and their rows from the cards, as in the other ha-* panels.

## 1.13.0 - 2026-11-29

### Features
- Optional live export price: declare an `export_price:` entity in `entities:` (or in the Settings tab) to value exported energy at the price of its half hour, like the existing import price. 15-minute spot prices work wherever the price sensor exposes its current value. Without it, the static `tariff.export` price is used; days recorded before the setting, and the part of a day before it, keep their flat-price valuation.

## 1.12.1 - 2026-11-29

### Fixes
- Battery capacity: a reading found as the energy left (FoxESS Modbus `bms_kwh_remaining`) is checked against the charge before use. On some models it is the battery's size — 10.7 kWh at 18 %, which read as the energy left gave 59.6 kWh. A reading that stays put while the charge moves by 10 points or more is now taken as the capacity, one that follows the charge as the energy left, and nothing is shown until the charge has moved enough to tell; what is learnt is kept across restarts, and once decided a stray reading (a BMS reconnecting) no longer changes it. A battery whose reading is the energy left (#34) shows no capacity for the first hours after the update, until its charge has moved by 10 points. Declared in YAML as `remaining_energy:`, it is trusted as the energy left at once; the YAML export of the Settings tab writes it as `capacity:` once it turned out to be the size, and leaves it out while not judged yet (#36).
- An MPPT input with nothing wired to it is left out as soon as it reads near 0 V while another string is lit, instead of waiting for 1 kWh of history, if it never produced (a string that did and reads 0 V now is a fault and stays shown): the FoxESS PV2 still showed as *String 2 · −67 %* the day after 1.12.0 (#36).

## 1.12.0 - 2026-11-29

### Features
- A battery that reports the energy left in it rather than its size gets its capacity from that energy and its state of charge (`remaining_energy:` in YAML; FoxESS Modbus `bms_kwh_remaining` detected), above 10 % of charge; the YAML export of the Settings tab writes it (#34).

### Fixes
- A detected string or panel that never produced while the installation did (an MPPT input with nothing wired to it, such as a FoxESS PV2) is left out instead of showing as a string lagging by 99 %; it comes back at the next detection once it produces, and a declared one always stays (#34).
- The battery charge line of the day's curve shows for a battery that reports no capacity (#34).
- FoxESS Modbus batteries are DC-coupled (hybrid inverters): the battery tile and the DC / AC diagram no longer say AC (#34).
- Settings: the roof planes are named *Roof planes* (fr *Pans de toit*) instead of *Panels*, and the panels list and the installation summary no longer show a lower-case *panels* title (#34).
- Production → Strings: the energy and the power of a string are on two lines instead of running into each other (`0,0 kWh0,0 kW`) (#34).
- DC / AC diagram: a long battery name is cut with an ellipsis (full name on hover) instead of running out of its box (#34).

## 1.11.0 - 2026-11-28

### Features
- FoxESS Modbus profile (#32): PV total, PV1, PV2… strings, grid, home load, and the battery's state of charge, state of health, cycles, charge and discharge power, temperature and energies.
- A battery's capacity can be read from a sensor (`capacity:` in YAML, kWh, Wh or MWh; a sensor in another unit, such as Ah, is ignored) instead of a fixed `capacity_kwh`; a capacity sensor found by a profile is converted from Wh too (#32).
- The YAML export of the Settings tab writes the batteries' `capacity`, `soh`, `cycles` and `temperature` sensors.

### Fixes
- The Energy dashboard's battery is no longer added a second time when a profile already reads a battery on the same device (#32).

## 1.10.0 - 2026-11-28

### Features
- Settings → Panels & strings: every panel and every string of the installation is declared by hand — a name, its kWp, its tilt and azimuth (0–360°), a power entity or a voltage and a current, and how it counts in the PV total (`count_in_total`: unset as before, `true` to add a string the `pv_power` meter does not read, `false` to leave it out). The list is editable from the panel and from the options flow (third step, `installation`), an empty list removes the declaration, and the units a profile detects are listed for reference so nothing is typed twice. The Production tab shows every string with its readable name instead of the first four.
- The orientation of each string (kWp, tilt, azimuth) drives the clear-sky model per string, at the location of Home Assistant: losses and specific yield are computed unit by unit next to the installation-wide figures, and the snapshot carries a `losses.strings[]` entry per unit. The installed capacity stays the planes' (the strings' only when no plane is declared).
- Units next to every value: each entity field of the Settings tab says which unit it expects (`uh`, `uh_color`), so a sensor is not mistaken for a percentage or a price.
- FusionSolarPlus (Huawei FusionSolar cloud) detected as an added solar source: the plant flow sensor gives the installation total, each inverter its own power, and the inverters only serve as strings when the plant flow sensor is missing — plant and inverters never add up twice.
- Translations: the new panel keys in the 21 other languages, the new options step in the 22 translation files.

### Fixes
- A unit only detected by a profile was written back as a declared one and counted a second time on top of the `pv_power` role: the settings payload now marks each row with `declared`, and only the rows the user declared (or edited) are saved.
- A string declared in YAML before 1.10.0 (to name an MPPT input behind the inverter's meter) is no longer added on top of `pv_power`: only `count_in_total: true` adds a unit to the meter, and the PV total is added up once, in the coordinator — the history and the snapshot no longer add the declared strings a second time.
- The kWp of the declared strings and panels is no longer added to the planes': the capacity is not counted twice.

## 1.9.0 - 2026-11-27

### Features
- Panels and strings declared in YAML (`panels:` / `strings:`, a power entity or a voltage and a current, an optional kWp): for template sensors or any setup no profile finds; one reading the same entity as a detected panel renames it (#28).
- Your own detection profiles in `/config/energy_hub/profiles/*.yaml`, kept across updates; one named like a built-in profile replaces it, an unreadable one is skipped with a warning (#28).

## 1.8.1 - 2026-11-27

### Fixes
- Tiles have the 10 px corner radius shared by the ha-* cards.

## 1.8.0 - 2026-11-26

### Features
- Large consumers (EV charger, heat pump, air conditioning, water heater…): detected from the Energy dashboard's individual devices (keyed by their entity, so reordering them keeps their history), or declared under `consumers:` in YAML (a power or an energy entity, a kind, a name). With an energy entity only, the power is the slope between two changes of the energy, timed by the state's last change. Overview: each one is a node under the home in the energy flow, and a slice stacked under the consumption curve of the day, or a stacked bar in the 7-day, 30-day and 12-month charts; the tooltips list them. Each kind has its MDI icon (ev-station, heat-pump-outline, air-conditioner, water-boiler, power-plug-outline) and colour. (#24)
- A second tariff per consumer: `import_price` prices the kWh it draws from the grid, and `separate_meter: true` puts it on its own meter (heat pump and EV tariffs): no solar reaches it, its energy is bought apart and added to the home's consumption, the bill and the savings use its price, and the offer comparator keeps to the main meter. Settings → Tariffs lists each consumer with its price and its meter. (#24)
- The snapshot carries the consumers (`consumers`: power now, energy, solar share and cost of the day), the curve and the period rows their powers and energies (`c`); the equivalent YAML of the Settings tab includes them.
- Demo: an EV charger on its own meter and price, and a heat pump (heating in winter, hot water every early afternoon).
- Translations: the new panel keys in the 21 other languages.

## 1.7.0 - 2026-11-25

### Features
- Settings: choose the entity behind every role (solar power and energy, grid power and import / export, home load, forecast, irradiance, tariff price and colour) from the options flow or the Sources section of the panel's Settings tab — an empty field keeps the automatic detection, and the choice wins over the YAML block.
- Alternative data source: a role accepts several entities. The solar power role adds them up (several arrays, FusionSolar and Indevolt for instance); for the other roles the first entity that answers wins (power, price, tariff colour, irradiance), so a Zigbee / Linky module can stand in for the inverter's meter; a fallback that answers keeps the installation online.
- Panel: a "Entities" box on top of the Sources tab, one row per role, the detected entity as placeholder and a Save button talking to the admin websocket `energy_hub/set_entities`.
- Snapshot: the roles payload now lists every role (`all`), the entities chosen in the options (`configured`) and the detected ones (`detected`).
- Translations: the new options step and the panel keys in all 21 languages.

## 1.6.0 - 2026-11-24

### Features
- Profile: Indevolt solar batteries (`indevolt`, GEN1 BK1600/BK2500 and GEN2 PG2000), from the core integration or the INDEVOLT custom one — PV power and total production, the DC inputs as strings, meter power, state of charge, battery power, temperature, cycles, rated capacity and total charge / discharge energy; the battery packs stay out of the battery list and the home load is derived (the AC output is what the device feeds the house).
- Profile: Denky D4 read as a Linky meter (`denky_d4`, Tasmota Teleinfo driver) — grid power from SINSTS or PAPP, imported energy from EAST, BASE or Tasmota's ENERGY total (off-peak meters included), exported energy from EAIT.

## 1.5.0 - 2026-11-24

### Features
- Profile: Hoymiles S-Miles Home (`hoymiles_home`, HiBattery and other S-Miles batteries) — PV, home load and grid power, total yield, PV1/PV2… per micro-inverter, battery state of charge, temperature and daily charge / discharge energy (#11).
- Batteries whose power is an unsigned magnitude: a profile can give `charge_power` and `discharge_power`, two positive sensors, and the hub signs the battery power from them.

## 1.4.1 - 2026-11-24

### Maintenance
- The frontend source is split into ES modules: `src/energy-hub-panel/` (entry `src/energy-hub-panel/index.js`), cut at its sections (the English strings in `strings.js`; the other languages stay `frontend/i18n/<lang>.json`, fetched on demand). `scripts/build-frontend.mjs` assembles them, in their original order, into `custom_components/energy_hub/frontend/energy-hub-panel.js`, no longer committed; the tests, the screenshots and the release build them first. The release zip is unchanged.

## 1.4.0 - 2026-11-23

### Features
- Finances: an offer comparator replays the last 12 months of grid draw, half hour by half hour, under each EDF offer (Tarif Bleu Base, Heures Creuses, Tempo; Zen Week-End, Zen Week-End Heures Creuses, Zen Flex), subscription included, and says what switching would save. The grid is EDF's, embedded and updated by release; `tariff: offers:` overrides it or adds an offer of your own.
- Tariff: the contract and power are read from Tarif EDF, the price of the kWh now from its price entity, the day's Tempo colour from Tarif EDF or RTE Tempo and the Zen Flex day from EDF Zen Flex; YAML `tariff: contract:`, `kva:`, `offpeak:`, `price:`, `color:`.
- Savings and the bill value each half hour at its price (Tempo colours, off-peak hours) instead of a flat price.
- Expected production from the best reference found: a measured irradiance sensor (W/m², weather stations such as Ecowitt or WeatherFlow), then the solar forecast, then a weather entity's cloud cover (Kasten-Czeplak), then the clear sky; Settings shows which one is used. YAML `weather:` and `entities: irradiance:`.
- Profiles: Tarif EDF, RTE Tempo, EDF Zen Flex.

## 1.3.0 - 2026-11-23

### Features
- Alerts go to Notify Hub (`notify.notify_hub`) when it is installed and no `notify:` is set; the Settings tab shows the target as detected.
- `notify:` accepts a notify entity (sent with `notify.send_message`) as well as a legacy notify action.
- Notifications are written in Home Assistant's language (22 languages; regional variants use their base language).

## 1.2.0 - 2026-11-23

### Features
- 20 more languages for the integration and the panel: German, Spanish, Italian, Dutch, Portuguese, Polish, Serbian (Cyrillic and Latin), Romanian, Danish, Swedish, Bulgarian, Russian, Ukrainian, Hungarian, Slovak, Czech, Slovenian, Latvian and Greek. The panel ships English and fetches the other languages from `frontend/i18n/` when Home Assistant uses one (regional variants such as `pt-BR` use their base language).

### Fixes
- Panel: the trend unit, the 30-day axis label and the last hour label of the charge chart are translated and no longer clipped.

## 1.1.0 - 2026-11-23

### Features
- Banner: alert bell with its count; the collapsed bar keeps a condensed status pill; on narrow screens Refresh moves to Settings.
- Overview: period selector (Today, 7 days, 30 days, 12 months) and clipping drawn hatched.
- Batteries: the selected battery drawn with its level and reserve, autonomy and capacity tiles, charge of the day with its projection, state of health over 3 years with its projection, modules, cells as a modules × cells heat map (deviation, voltage, temperature) with balancing dots and drifting cells outlined, cell detail with its 30-day curve and drift diagnosis, spread trend projected to the threshold.
- Losses: events with their status (recurring, to watch, resolved), dates, days and energy.
- Finances: gains calendar over 6 weeks and the bill with and without solar.
- Settings: sub-tabs Sources, Installation, Tariffs, Alerts and YAML; clickable DC/AC layout with each element's capabilities and entities; attachment suggestions (a BMS to its battery, with how well their charges match); data quality of the last 24 hours; configuration checks with an action each.
- YAML: `cell_temperatures` and `cells_per_module` for a battery.

## 1.0.0 - 2026-11-23

### Features
- First release: Energy Hub integration and sidebar panel for solar installations.
- Detection of the installation from the Energy dashboard settings and 21 integration profiles (beta): Enphase Envoy, Huawei Solar, SolarEdge, SolarEdge Modbus Multi, Fronius, SMA, Solax Modbus, Solarman, Victron GX, Tesla Powerwall, OpenDTU / AhoyDTU, Anker Solix, EcoFlow Cloud, Zendure, Marstek Local API, Beem Energy, BLE Battery Management, ZLinky, Teleinfo, Forecast.Solar, Solcast; YAML to override any role, battery or price.
- Panel with an illustrated banner folding into a compact bar, and six tabs: Overview (energy flow, KPIs with their trend, day curve, alerts), Production (per-panel roof, strings, performance index, 12 months), Batteries (fleet, each battery, cells heat map and spread projection), Losses (cascade, clipping heat map, causes, events), Finances (payback ring, break-even projection with a price-rise slider, gains), Settings (configuration check, sources and capabilities, entities and freshness, YAML).
- Loss detection after the PV monitoring literature: clipping (PVAnalytics), soiling (RdTools SRR), degradation (year-on-year), recurring shading per panel, string and panel mismatch, export limitation, unavailability; performance index after IEC 61724-1.
- 12 sensors, the `energy_hub_alert` event, optional daily notifications and a sidebar badge with the number of alerts.
- Demo mode with a simulated installation and more than a year of history.
- English and French.
