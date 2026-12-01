"""Battery health estimated from the charges, and the coupling of a battery declared in YAML (#47)."""

from datetime import date, datetime, timedelta, timezone

from custom_components.energy_hub import engine
from custom_components.energy_hub.config import parse
from custom_components.energy_hub.history import BatteryReading, History, Reading
from custom_components.energy_hub.sources import BatterySource, Installation, _apply_yaml

TZ = timezone(timedelta(hours=1))
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=TZ)


def _day_full_then_half(history: History, day: date, capacity_kwh: float) -> None:
    """Full at midnight, emptied to 20 % by dawn, charged back to 50 % only (a cloudy day)."""
    start = datetime(day.year, day.month, day.day, tzinfo=TZ)
    t0 = start.timestamp()
    steps = (
        [(100.0, -2.0)] + [(100.0 - 10 * i, -2.0) for i in range(1, 9)] + [(20.0 + 10 * i, 1.5) for i in range(1, 4)]
    )
    for i, (soc, kw) in enumerate(steps):
        when = start + timedelta(minutes=10 * i)
        history.add(Reading(t=t0 + 600 * i, batteries=[BatteryReading("b", soc, kw, capacity_kwh=capacity_kwh)]), when)


def test_soc_gained_is_paired_with_the_energy_charged() -> None:
    history = History()
    _day_full_then_half(history, date(2026, 11, 20), 10.0)
    record = history.days["2026-11-20"]
    assert record["soc_max"]["b"] - record["soc_min"]["b"] == 80  # the old estimate's span: not one charge
    assert record["soc_up"]["b"] == 30  # what the charge actually gained


def test_health_is_not_estimated_from_unrelated_min_and_max() -> None:
    """Read against the day's 80-point span, 5 kWh charged gave a 61 % health; the charge gained 50 points (#47)."""
    history = History()
    for d in range(10, 20):
        rec = history.day(date(2026, 11, d))
        rec["soc_min"]["b"], rec["soc_max"]["b"] = 20.0, 100.0
        rec["batt_in"]["b"] = 5.0
        rec["soc_up"] = {"b": 50.0}
    reading = Reading(t=NOW.timestamp(), batteries=[BatteryReading("b", 50.0, 0.0, capacity_kwh=10.0)])
    snap = engine.build_snapshot(history, Installation(), parse({}), reading, NOW)
    battery = snap["batteries"]["items"][0]
    assert battery["soh"] == 97.0  # 5 kWh x 0.97 for 50 % of 10 kWh
    assert battery["soh_estimated"] is True


def test_no_health_estimate_against_an_assumed_capacity() -> None:
    history = History()
    for d in range(10, 20):
        rec = history.day(date(2026, 11, d))
        rec["batt_in"]["b"] = 3.0
        rec["soc_up"] = {"b": 60.0}
    reading = Reading(t=NOW.timestamp(), batteries=[BatteryReading("b", 50.0, 0.0)])
    snap = engine.build_snapshot(history, Installation(), parse({}), reading, NOW)
    battery = snap["batteries"]["items"][0]
    assert battery["capacity_estimated"] is True
    assert battery["soh"] is None


def test_a_yaml_battery_takes_the_platform_of_its_sensors() -> None:
    cfg = parse({"batteries": {"house": {"soc": "sensor.inv_battery_soc", "power": "sensor.inv_battery_power"}}})
    inst = Installation()
    _apply_yaml(cfg, inst, [], {"sensor.inv_battery_soc": "solax_modbus"})
    assert inst.batteries[0].platform == "solax_modbus"
    assert engine.views.coupling(inst.batteries[0].platform) == "dc"
    # Sensors no integration owns (templates): still "yaml".
    inst = Installation()
    _apply_yaml(cfg, inst, [])
    assert inst.batteries[0].platform == "yaml"


def test_the_coupling_declared_in_yaml_wins() -> None:
    cfg = parse({"batteries": {"house": {"soc": "sensor.batt_soc", "coupling": "dc"}}})
    inst = Installation()
    _apply_yaml(cfg, inst, [])
    assert inst.batteries[0].coupling == "dc"
    reading = Reading(t=NOW.timestamp(), batteries=[BatteryReading("house", 50.0, 0.0, capacity_kwh=10.0)])
    snap = engine.build_snapshot(History(), inst, parse({}), reading, NOW)
    battery = snap["batteries"]["items"][0]
    assert battery["platform"] == "yaml"
    assert battery["coupling"] == "dc"
    # A detected battery keeps the platform guess.
    assert BatterySource("x", "X", "victron").coupling is None


def _state(value: str, unit: str | None = None):
    from homeassistant.core import State

    return State("sensor.batt_soh", value, {"unit_of_measurement": unit} if unit else {})


def test_a_health_sensor_reading_a_capacity_is_left_out() -> None:
    """A BYD HVS 10.2 showed a 10240 % health: the sensor read its capacity in Wh (#47)."""
    from custom_components.energy_hub.coordinator import soh_percent

    assert soh_percent(_state("10240")) is None
    assert soh_percent(_state("10.24", "kWh")) is None
    assert soh_percent(_state("98", "%")) == 98
    assert soh_percent(_state("0.97")) == 97  # a fraction without unit
    assert soh_percent(_state("unavailable")) is None


def test_the_health_trend_skips_implausible_days() -> None:
    history = History()
    for d in range(1, 21):
        history.day(date(2026, 11, d))["soh"] = {"b": 10240.0 if d < 5 else 98.0}
    trend = engine.views.soh_trend(history, "b", date(2026, 11, 21))
    assert trend is not None
    assert all(v <= 100 for _k, v in trend["points"])
