"""FusionSolarPlus: plant total feeds pv_power, MPPT inputs are strings, optimizers are panels.

The integration's entity ids are mixed: the plant's flow and grid energies carry the `fsp_<serial>_` prefix,
the plant's own energies (`today_energy`, `total_energy`) and every inverter sensor (`pv_1_input_power`,
`optimizer_<sn>_output_power`, `rated_power`) do not. The profile anchors every pattern on the suffix, so
neither naming scheme breaks the detection.
"""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.energy_hub.config import parse
from custom_components.energy_hub.const import DOMAIN
from custom_components.energy_hub.coordinator import EnergyHubCoordinator
from custom_components.energy_hub.history import Reading
from custom_components.energy_hub.sources import discover, load_profiles

PLATFORM = "fusionsolarplus"
PLANT_SERIAL = "ne_151700628"


def _sensor(hass: HomeAssistant, object_id: str, value: str, unit: str) -> None:
    hub = MockConfigEntry(domain=PLATFORM)
    hub.add_to_hass(hass)
    er.async_get(hass).async_get_or_create("sensor", PLATFORM, object_id, suggested_object_id=object_id)
    hass.states.async_set(f"sensor.{object_id}", value, {"unit_of_measurement": unit})


def _installation_with_plant(hass: HomeAssistant) -> None:
    # The plant: flow and grid energies carry the serial prefix, the plant's own energies do not.
    _sensor(hass, f"fsp_{PLANT_SERIAL}_flow_solar_power", "2.4", "kW")
    _sensor(hass, f"fsp_{PLANT_SERIAL}_imported_grid_energy", "1200.0", "kWh")
    _sensor(hass, f"fsp_{PLANT_SERIAL}_pv_feed_in_energy", "800.0", "kWh")
    _sensor(hass, "today_energy", "11.6", "kWh")
    _sensor(hass, "total_energy", "4821.3", "kWh")
    # The inverter: its own share and the two MPPT inputs, without any prefix.
    _sensor(hass, "rated_power", "5.0", "kW")
    _sensor(hass, "pv_1_input_power", "620.0", "W")
    _sensor(hass, "pv_1_input_voltage", "230.0", "V")
    _sensor(hass, "pv_1_input_current", "2.7", "A")
    _sensor(hass, "pv_2_input_power", "610.0", "W")
    _sensor(hass, "pv_2_input_voltage", "228.0", "V")
    _sensor(hass, "pv_2_input_current", "2.6", "A")
    # One optimizer per panel.
    for sn in ("jv22b9121163", "ns22b9323033"):
        _sensor(hass, f"optimizer_{sn}_output_power", "155.0", "W")


def _read(hass: HomeAssistant, inst) -> Reading:
    entry = MockConfigEntry(domain=DOMAIN, options={})
    entry.add_to_hass(hass)
    coordinator = EnergyHubCoordinator(hass, entry, parse({}, {}))
    coordinator.installation = inst
    reading, _ages = coordinator._read(dt_util.now())
    return reading


async def test_fusionsolarplus_plant_total_drives_pv_power(hass: HomeAssistant) -> None:
    """The plant flow sensor is the total; MPPT inputs are strings, optimizers are panels, grouped by system."""
    _installation_with_plant(hass)
    inst = discover(hass, parse({}, {}), None, load_profiles())

    (source,) = [s for s in inst.sources if s.platform == PLATFORM]
    assert source.role == "pv"
    assert inst.roles["pv_power"] == f"sensor.fsp_{PLANT_SERIAL}_flow_solar_power"
    assert inst.roles["pv_energy"] == "sensor.total_energy"
    assert inst.roles["inverter_max_power"] == "sensor.rated_power"
    assert inst.roles["grid_import_energy"] == f"sensor.fsp_{PLANT_SERIAL}_imported_grid_energy"
    assert inst.roles["grid_export_energy"] == f"sensor.fsp_{PLANT_SERIAL}_pv_feed_in_energy"
    assert [s.power for s in inst.strings] == ["sensor.pv_1_input_power", "sensor.pv_2_input_power"]
    assert [u.power for u in inst.units] == [
        "sensor.optimizer_jv22b9121163_output_power",
        "sensor.optimizer_ns22b9323033_output_power",
    ]
    assert {u.system for u in (*inst.strings, *inst.units)} == {"FusionSolarPlus"}

    reading = _read(hass, inst)
    assert reading.pv_kw == 2.4  # the plant total, not 2.4 + strings + optimizers


async def test_fusionsolarplus_inverters_only_fall_back_to_strings(hass: HomeAssistant) -> None:
    """No plant flow sensor: the MPPT inputs add up to the production."""
    _sensor(hass, "pv_1_input_power", "620.0", "W")
    _sensor(hass, "pv_1_input_voltage", "230.0", "V")
    _sensor(hass, "pv_1_input_current", "2.7", "A")
    _sensor(hass, "pv_2_input_power", "610.0", "W")
    _sensor(hass, "pv_2_input_voltage", "228.0", "V")
    _sensor(hass, "pv_2_input_current", "2.6", "A")

    inst = discover(hass, parse({}, {}), None, load_profiles())

    assert "pv_power" not in inst.roles
    assert len(inst.strings) == 2
    assert _read(hass, inst).pv_kw == 1.23  # 0.62 + 0.61
