"""FoxESS Modbus (issues #32, #34): strings, battery SoC / SoH / cycles, a capacity sensor or the energy left, the
Energy dashboard's battery not added a second time, an unused PV2 input."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.energy_hub import settings_yaml
from custom_components.energy_hub.config import parse
from custom_components.energy_hub.const import DOMAIN
from custom_components.energy_hub.coordinator import EnergyHubCoordinator, capacity_from_remaining
from custom_components.energy_hub.history import BatteryReading, History, Reading
from custom_components.energy_hub.sources import (
    BatterySource,
    Installation,
    UnitSource,
    discover,
    drop_unused_units,
    load_profiles,
)
from custom_components.energy_hub.views import coupling

PLATFORM = "foxess_modbus"
SENSORS = {
    "pv_power_now": ("3.1", "kW"),
    "pv1_power": ("1.9", "kW"),
    "pv1_voltage": ("380", "V"),
    "pv1_current": ("5.0", "A"),
    "pv2_power": ("1.2", "kW"),
    "solar_energy_total": ("8123.4", "kWh"),
    "grid_ct": ("0.4", "kW"),
    "feed_in_energy_total": ("2110.0", "kWh"),
    "grid_consumption_energy_total": ("3005.2", "kWh"),
    "load_power": ("1.6", "kW"),
    "battery_soc": ("64", "%"),
    "battery_soh": ("97", "%"),
    "bms_cycle_count": ("312", None),
    "battery_charge": ("1.1", "kW"),
    "battery_discharge": ("0", "kW"),
    "battery_temp": ("21.5", "°C"),
    "battery_charge_total": ("2950.1", "kWh"),
    "battery_discharge_total": ("2801.7", "kWh"),
    "bms_design_capacity": ("10360", "Wh"),
}


def _inverter(hass: HomeAssistant, prefix: str = "foxessmodbus_") -> str:
    entry = MockConfigEntry(domain=PLATFORM)
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(PLATFORM, "inv1")}, name="FoxESS H1"
    )
    reg = er.async_get(hass)
    for signal, (value, unit) in SENSORS.items():
        object_id = f"{prefix}{signal}"
        reg.async_get_or_create("sensor", PLATFORM, object_id, suggested_object_id=object_id, device_id=device.id)
        hass.states.async_set(f"sensor.{object_id}", value, {"unit_of_measurement": unit} if unit else {})
    return device.id


def _read(hass: HomeAssistant, inst):
    entry = MockConfigEntry(domain=DOMAIN, options={})
    entry.add_to_hass(hass)
    coordinator = EnergyHubCoordinator(hass, entry, parse({}, {}))
    coordinator.installation = inst
    reading, _ages = coordinator._read(dt_util.now())
    return reading


async def test_foxess_modbus_profile(hass: HomeAssistant) -> None:
    _inverter(hass)
    inst = discover(hass, parse({}, {}), None, load_profiles())

    p = "sensor.foxessmodbus_"
    assert inst.roles["pv_power"] == f"{p}pv_power_now"
    assert inst.roles["pv_energy"] == f"{p}solar_energy_total"
    assert inst.roles["grid_power"] == f"{p}grid_ct"
    assert inst.roles["load_power"] == f"{p}load_power"
    assert [s.power for s in inst.strings] == [f"{p}pv1_power", f"{p}pv2_power"]
    (battery,) = inst.batteries
    assert battery.soc == f"{p}battery_soc"
    assert (battery.soh, battery.cycles) == (f"{p}battery_soh", f"{p}bms_cycle_count")
    assert (battery.charge_power, battery.discharge_power) == (f"{p}battery_charge", f"{p}battery_discharge")

    reading = _read(hass, inst)
    assert reading.pv_kw == 3.1  # the inverter's total, the strings are inside it
    (b,) = reading.batteries
    assert b.capacity_kwh == 10.36  # Wh converted
    assert (b.soc, b.soh, b.cycles) == (64.0, 97.0, 312.0)
    assert b.power_kw == 1.1  # charging


async def test_foxess_modbus_without_a_prefix(hass: HomeAssistant) -> None:
    _inverter(hass, prefix="")
    inst = discover(hass, parse({}, {}), None, load_profiles())
    assert inst.roles["pv_power"] == "sensor.pv_power_now"
    assert len(inst.strings) == 2


async def test_yaml_battery_capacity_sensor(hass: HomeAssistant) -> None:
    """`capacity:` reads the capacity from a sensor (kWh / Wh); `capacity_kwh` still wins when both are set."""
    _inverter(hass)
    hass.states.async_set("sensor.my_capacity", "11.2", {"unit_of_measurement": "kWh"})
    yaml = {"batteries": {"house": {"soc": "sensor.foxessmodbus_battery_soc", "capacity": "sensor.my_capacity"}}}
    inst = discover(hass, parse(yaml, {}), None, load_profiles())
    (battery,) = inst.batteries
    assert battery.key == "house"
    assert battery.capacity_entity == "sensor.my_capacity"
    assert _read(hass, inst).batteries[0].capacity_kwh == 11.2

    hass.states.async_set("sensor.my_capacity", "200", {"unit_of_measurement": "Ah"})
    assert _read(hass, inst).batteries[0].capacity_kwh is None  # a charge, not an energy: not read as 200 kWh

    yaml["batteries"]["house"]["capacity_kwh"] = 10
    inst = discover(hass, parse(yaml, {}), None, load_profiles())
    assert _read(hass, inst).batteries[0].capacity_kwh == 10


async def test_energy_dashboard_battery_not_added_twice(hass: HomeAssistant) -> None:
    """The Energy dashboard's battery on the device a profile already read is the same battery (#32)."""
    _inverter(hass)
    reg = er.async_get(hass)
    # A second battery-class sensor on the inverter: the prefs would pick it as another SoC.
    device_id = reg.async_get("sensor.foxessmodbus_battery_soc").device_id
    reg.async_get_or_create(
        "sensor",
        PLATFORM,
        "bms_soc_alt",
        suggested_object_id="foxessmodbus_aaa_soc",
        device_id=device_id,
        original_device_class="battery",
    )
    prefs = {
        "energy_sources": [
            {
                "type": "battery",
                "stat_energy_from": "sensor.foxessmodbus_battery_discharge_total",
                "stat_energy_to": "sensor.foxessmodbus_battery_charge_total",
            }
        ]
    }
    inst = discover(hass, parse({}, {}), prefs, load_profiles())
    assert [b.soc for b in inst.batteries] == ["sensor.foxessmodbus_battery_soc"]


# ---- issue #34: a FoxESS that reports the energy left rather than its capacity, an unused PV2 input


async def test_capacity_from_the_energy_left(hass: HomeAssistant) -> None:
    """Without a capacity sensor, `bms_kwh_remaining` divided by the SoC gives the capacity (#34)."""
    _inverter(hass)
    hass.states.async_set("sensor.foxessmodbus_bms_design_capacity", "unavailable")
    reg = er.async_get(hass)
    device_id = reg.async_get("sensor.foxessmodbus_battery_soc").device_id
    object_id = "foxessmodbus_bms_kwh_remaining"
    reg.async_get_or_create("sensor", PLATFORM, object_id, suggested_object_id=object_id, device_id=device_id)
    hass.states.async_set(f"sensor.{object_id}", "3.33", {"unit_of_measurement": "kWh"})
    inst = discover(hass, parse({}, {}), None, load_profiles())
    (battery,) = inst.batteries
    assert battery.remaining_energy == f"sensor.{object_id}"
    assert inst.entity_ids() >= {f"sensor.{object_id}"}
    assert _read(hass, inst).batteries[0].capacity_kwh == 5.2  # 3.33 kWh left at 64 %

    # A YAML battery on the same SoC keeps the entity the profile found.
    yaml = {"batteries": {"foxess_modbus_0": {"soc": "sensor.foxessmodbus_battery_soc", "reserve": 10}}}
    inst = discover(hass, parse(yaml, {}), None, load_profiles())
    assert _read(hass, inst).batteries[0].capacity_kwh == 5.2

    # Nearly empty, the rounding of the energy left would blow the capacity up: nothing rather than a wrong figure.
    hass.states.async_set("sensor.foxessmodbus_battery_soc", "6", {"unit_of_measurement": "%"})
    assert _read(hass, inst).batteries[0].capacity_kwh is None


def test_capacity_from_remaining_bounds() -> None:
    assert capacity_from_remaining(0.9, 18) == 5.0
    assert capacity_from_remaining(None, 50) is None
    assert capacity_from_remaining(2.0, None) is None
    assert capacity_from_remaining(0.3, 5) is None


def test_foxess_battery_is_dc_coupled() -> None:
    """The H1 / H3 / KH are hybrid inverters: the battery sits on their DC bus (#34)."""
    assert coupling("foxess_modbus") == "dc"


def test_charge_curve_without_a_capacity() -> None:
    """The fleet's charge is still recorded when a battery reports no capacity: a plain mean (#34)."""
    h = History()
    h.add(Reading(t=1_700_000_000, batteries=[BatteryReading("b", 18.0, 0.0)]), dt_util.now())
    assert h._open["sum"]["soc"][0] == 18.0
    h2 = History()
    batteries = [BatteryReading("a", 20.0, 0.0, capacity_kwh=10.0), BatteryReading("b", 80.0, 0.0, capacity_kwh=5.0)]
    h2.add(Reading(t=1_700_000_000, batteries=batteries), dt_util.now())
    assert h2._open["sum"]["soc"][0] == 40.0  # weighted by capacity when every one is known


def test_unused_inputs_are_left_out() -> None:
    """A detected input that never produced while the installation did is an unused MPPT: left out (#34). One the
    user declared, or one producing now, stays."""
    days = {
        "2026-11-27": {"pv": 6.0, "strings": {"String 1": 2.0}, "units": {"P1": 0.4}},
        "2026-11-28": {"pv": 5.0, "strings": {"String 1": 1.5, "String 2": 0.0}, "units": {"P1": 0.3}},
    }

    def inst() -> Installation:
        return Installation(
            strings=[UnitSource("String 1", "sensor.pv1"), UnitSource("String 2", "sensor.pv2")],
            units=[UnitSource("P1", "sensor.p1"), UnitSource("P2", "sensor.p2"), UnitSource("Mine", declared=True)],
        )

    i = inst()
    assert drop_unused_units(i, days, set()) == ["String 2", "P2"]
    assert [u.name for u in i.strings] == ["String 1"]
    assert [u.name for u in i.units] == ["P1", "Mine"]

    i = inst()
    assert drop_unused_units(i, days, {"String 2"}) == ["P2"]  # wired since: it produces now

    i = inst()
    assert drop_unused_units(i, {"2026-11-28": {"pv": 0.2, "strings": {}, "units": {}}}, set()) == []  # too early
    assert len(i.strings) == 2


def test_yaml_export_writes_the_energy_left() -> None:
    battery = BatterySource("foxess_modbus_0", "FoxESS", "foxess_modbus", soc="sensor.soc")
    battery.remaining_energy = "sensor.bms_kwh_remaining"
    text = settings_yaml(parse({}, {}), Installation(batteries=[battery]))
    assert "      remaining_energy: sensor.bms_kwh_remaining" in text
    assert parse({"batteries": {"b": {"remaining_energy": "sensor.left"}}}, {}).batteries[0].remaining_energy == (
        "sensor.left"
    )


async def test_detection_leaves_out_an_unused_pv2(hass: HomeAssistant) -> None:
    """The reporter's setup (#34): PV1 wired and declared in YAML, PV2 found by the profile but always at 0."""
    _inverter(hass)
    hass.states.async_set("sensor.foxessmodbus_pv2_power", "0", {"unit_of_measurement": "kW"})
    yaml = {"strings": [{"name": "PV-O1", "power": "sensor.foxessmodbus_pv1_power", "kwp": 3}]}
    entry = MockConfigEntry(domain=DOMAIN, options={})
    entry.add_to_hass(hass)
    coordinator = EnergyHubCoordinator(hass, entry, parse(yaml, {}))
    coordinator.profiles = load_profiles()
    await coordinator._async_discover()
    assert [s.name for s in coordinator.installation.strings] == ["PV-O1", "String 2"]  # no history yet: kept

    coordinator.history.days = {"2026-11-28": {"pv": 4.2, "strings": {"PV-O1": 1.8}, "units": {}}}
    await coordinator._async_discover()
    assert [s.name for s in coordinator.installation.strings] == ["PV-O1"]

    hass.states.async_set("sensor.foxessmodbus_pv2_power", "0.4", {"unit_of_measurement": "kW"})
    await coordinator._async_discover()
    assert [s.name for s in coordinator.installation.strings] == ["PV-O1", "String 2"]  # wired since: back
