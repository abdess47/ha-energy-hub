"""Batteries of the Energy dashboard measured per direction (Home Assistant 2026.12)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.energy_hub.config import parse
from custom_components.energy_hub.sources import discover, load_profiles


def _battery_device(hass: HomeAssistant) -> None:
    """A battery of an integration no profile knows: its SoC and per-direction energies on one device."""
    entry = MockConfigEntry(domain="some_battery")
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={("some_battery", "1")})
    reg = er.async_get(hass)
    for object_id, device_class in (
        ("bat_soc", "battery"),
        ("bat_from_solar", "energy"),
        ("bat_from_grid", "energy"),
        ("bat_to_home", "energy"),
        ("bat_capacity", "energy_storage"),
    ):
        reg.async_get_or_create(
            "sensor",
            "some_battery",
            object_id,
            suggested_object_id=object_id,
            device_id=device.id,
            original_device_class=device_class,
            config_entry=entry,
        )
        hass.states.async_set(f"sensor.{object_id}", "1")


async def test_battery_per_direction(hass: HomeAssistant) -> None:
    """No total energies: the per-direction ones, its SoC, name and capacity from the dashboard."""
    _battery_device(hass)
    prefs = {
        "energy_sources": [
            {
                "type": "battery",
                "name": "Garage battery",
                "stat_energy_from_solar": "sensor.bat_from_solar",
                "stat_energy_from_grid": "sensor.bat_from_grid",
                "stat_energy_to_home": "sensor.bat_to_home",
                "stat_soc": "sensor.bat_soc",
                "entity_capacity": "sensor.bat_capacity",
            }
        ]
    }
    inst = discover(hass, parse({}, {}), prefs, load_profiles())
    (battery,) = inst.batteries
    assert battery.soc == "sensor.bat_soc"
    assert battery.name == "Garage battery"
    assert battery.charge_energy == "sensor.bat_from_solar"
    assert battery.discharge_energy == "sensor.bat_to_home"
    assert battery.capacity_entity == "sensor.bat_capacity"


async def test_battery_soc_found_on_its_device(hass: HomeAssistant) -> None:
    """Without stat_soc, the SoC is the battery sensor of the device of its energies; a capacity in kWh is kept."""
    _battery_device(hass)
    prefs = {"energy_sources": [{"type": "battery", "stat_energy_to_home": "sensor.bat_to_home", "capacity": 9.6}]}
    inst = discover(hass, parse({}, {}), prefs, load_profiles())
    (battery,) = inst.batteries
    assert battery.soc == "sensor.bat_soc"
    assert battery.capacity_kwh == 9.6
    assert battery.name == "Battery"
