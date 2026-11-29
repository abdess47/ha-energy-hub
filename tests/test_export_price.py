"""Optional live export price: role fallback and per-reading valuation."""

from datetime import date, datetime, timedelta, timezone

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.energy_hub import engine
from custom_components.energy_hub.config import parse
from custom_components.energy_hub.const import DOMAIN
from custom_components.energy_hub.coordinator import EnergyHubCoordinator
from custom_components.energy_hub.history import History, Reading
from custom_components.energy_hub.sources import Installation

TODAY = date(2026, 11, 29)
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone(timedelta(hours=1)))


async def test_no_export_price_role_keeps_flat_valuation(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(domain=DOMAIN, options={})
    entry.add_to_hass(hass)
    coordinator = EnergyHubCoordinator(hass, entry, parse({"tariff": {"export": 0.04}}))
    coordinator.installation = Installation()
    assert coordinator._export_price() is None


async def test_export_price_role_and_flat_fallback(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(domain=DOMAIN, options={})
    entry.add_to_hass(hass)
    coordinator = EnergyHubCoordinator(hass, entry, parse({"tariff": {"export": 0.04}}))
    coordinator.installation = Installation(roles={"export_price": "sensor.export_price"})
    hass.states.async_set("sensor.export_price", "0.12")
    assert coordinator._export_price() == 0.12
    hass.states.async_set("sensor.export_price", "unavailable")
    assert coordinator._export_price() == 0.04


def test_live_export_price_is_used_in_finances() -> None:
    cfg = parse({"tariff": {"export": 0.04}})
    history = History()
    rec = history.day(TODAY)
    rec["export"] = 10.0
    rec["pv"] = 20.0
    rec["export_eur"] = 5.0
    reading = Reading(t=NOW.timestamp(), export_price=0.5)
    snapshot = engine.build_snapshot(history, Installation(), cfg, reading, NOW)
    assert snapshot["finances"]["export_price"] == 0.5
    assert snapshot["today"]["export_savings"] == 5.0


def test_old_days_use_flat_export_price() -> None:
    cfg = parse({"tariff": {"export": 0.04}})
    history = History()
    rec = history.day(TODAY)
    rec["export"] = 10.0
    rec["pv"] = 20.0
    snapshot = engine.build_snapshot(history, Installation(), cfg, None, NOW)
    assert snapshot["finances"]["export_price"] == 0.04
    assert snapshot["today"]["export_savings"] == 0.4


def test_day_partly_priced_keeps_flat_price_for_the_rest() -> None:
    cfg = parse({"tariff": {"export": 0.04}})
    history = History()
    rec = history.day(TODAY)
    rec["export"] = 10.0
    rec["pv"] = 20.0
    rec["export_eur"] = 2.0  # 4 kWh sold at 0.5 once the entity was set
    rec["export_priced"] = 4.0
    snapshot = engine.build_snapshot(history, Installation(), cfg, None, NOW)
    assert snapshot["today"]["export_savings"] == 2.24  # 2.0 + 6 kWh x 0.04


def test_history_values_export_at_the_reading_price() -> None:
    history = History()
    t0 = NOW.timestamp()
    for i in range(4):  # 30 minutes in 10-minute steps
        history.add(Reading(t=t0 + 600 * i, grid_kw=-2.0, pv_kw=3.0, export_price=0.5), NOW + timedelta(minutes=10 * i))
    rec = history.day(TODAY)
    assert round(rec["export_priced"], 6) == round(rec["export"], 6) == 1.0
    assert round(rec["export_eur"], 6) == 0.5


def test_history_without_export_price_records_no_live_value() -> None:
    history = History()
    t0 = NOW.timestamp()
    for i in range(4):
        history.add(Reading(t=t0 + 600 * i, grid_kw=-2.0, pv_kw=3.0), NOW + timedelta(minutes=10 * i))
    rec = history.day(TODAY)
    assert rec["export"] > 0
    assert "export_eur" not in rec
