"""Which entities feed Energy Hub, in three layers (later ones win):

1. the Energy dashboard's preferences (``energy/get_prefs``): solar, grid and battery energies and their powers;
2. the profile of each source integration (``profiles/<integration>.yaml``): roles, strings, micro-inverters,
   batteries, signs and capabilities, matched on the entity ids of that integration;
3. the user's YAML (``entities:``, ``batteries:``, ``consumers:``, ``forecast:``, ``ignore:``).

Large consumers come from the Energy dashboard's individual devices and from ``consumers:``.

Every capability carries a status: ``provided`` by the source, ``estimated`` by the hub, or ``absent``.
"""

from __future__ import annotations

import fnmatch
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .config import MULTI_ROLES, BatteryConfig, ConsumerConfig, HubConfig, UnitConfig

_LOGGER = logging.getLogger(__name__)

PROFILES_DIR = Path(__file__).parent / "profiles"
DEFAULT_CAPACITY_KWH = 5.0


@dataclass(slots=True)
class Profile:
    key: str
    name: str
    platform: str
    status: str
    url: str
    roles: dict[str, list[re.Pattern]]
    strings: dict[str, list[re.Pattern]]
    units: dict[str, list[re.Pattern]]
    battery: dict[str, list[re.Pattern]]
    signs: dict[str, str]
    capabilities: dict[str, str]
    match_device: list[re.Pattern]


def _patterns(section: dict[str, list[str]] | None) -> dict[str, list[re.Pattern]]:
    return {k: [re.compile(p) for p in v] for k, v in (section or {}).items()}


def load_profiles(directory: Path = PROFILES_DIR, user_directory: Path | None = None) -> list[Profile]:
    """Every profile of the integration, then the user's (blocking: run in the executor).

    The user's profiles (``/config/energy_hub/profiles/*.yaml``) survive the updates of the integration; one
    named like a built-in profile replaces it. A user profile that cannot be read is skipped with a warning.
    """
    profiles = {p.key: p for p in _read_profiles(directory, strict=True)}
    if user_directory is not None and user_directory.is_dir():
        for profile in _read_profiles(user_directory, strict=False):
            profiles[profile.key] = profile
    return list(profiles.values())


def _read_profiles(directory: Path, strict: bool) -> list[Profile]:
    profiles = []
    for path in sorted(directory.glob("*.yaml")):
        try:
            profiles.append(_profile(path))
        except (OSError, yaml.YAMLError, KeyError, TypeError, AttributeError, re.error) as err:
            if strict:
                raise
            _LOGGER.warning("Energy Hub: user profile %s skipped: %s", path, err)
    return profiles


def _profile(path: Path) -> Profile:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Profile(
        key=path.stem,
        name=raw["name"],
        platform=raw["platform"],
        status=raw.get("status", "beta"),
        url=raw.get("url", ""),
        roles=_patterns(raw.get("roles")),
        strings=_patterns(raw.get("strings")),
        units=_patterns(raw.get("units")),
        battery=_patterns(raw.get("battery")),
        signs=dict(raw.get("signs") or {}),
        capabilities=dict(raw.get("capabilities") or {}),
        match_device=[re.compile(p, re.IGNORECASE) for p in raw.get("match_device", [])],
    )


@dataclass(slots=True)
class UnitSource:
    """A string / MPPT input or a micro-inverter: power, or voltage and current to multiply."""

    name: str
    power: str | None = None
    voltage: str | None = None
    current: str | None = None
    kwp: float | None = None
    # Orientation of the plane behind the unit when it differs from the plane's (None: the plane's).
    tilt: float | None = None
    azimuth: float | None = None
    # How the unit counts in the PV total (see UnitConfig.count_in_total), whether the user declared it (YAML or
    # options), and whether it is a unit of its own rather than a detected one renamed: only such a unit, with
    # count_in_total true, is added on top of the pv_power role — a detected one is already inside the meter's.
    count_in_total: bool | None = None
    declared: bool = False
    standalone: bool = False
    # The system (installation) the unit belongs to, the source integration's name; YAML may override it.
    system: str | None = None


@dataclass(slots=True)
class BatterySource:
    key: str
    name: str
    platform: str
    soc: str | None = None
    power: str | None = None
    charge_positive: bool = True
    # Sources with an unsigned battery power give charge and discharge as two positive sensors instead.
    charge_power: str | None = None
    discharge_power: str | None = None
    capacity_kwh: float | None = None
    capacity_entity: str | None = None
    # The energy left in the battery (kWh): with the SoC it gives the capacity when nothing reports it (FoxESS #34).
    remaining_energy: str | None = None
    # Declared in YAML as the energy left: trusted as such, not judged on how it moves with the SoC (#36).
    remaining_declared: bool = False
    # What that reading turned out to be, once the charge moved enough: "remaining" or "capacity" (None: not yet).
    energy_left_kind: str | None = None
    reserve: float = 10.0
    soh: str | None = None
    cycles: str | None = None
    temperature: str | None = None
    charge_energy: str | None = None
    discharge_energy: str | None = None
    cells: list[str] = field(default_factory=list)
    cells_attribute: str | None = None
    cell_temperatures: list[str] = field(default_factory=list)
    cells_per_module: int | None = None
    # "dc" or "ac" when the YAML says so; None: guessed from the platform.
    coupling: str | None = None


@dataclass(slots=True)
class ConsumerSource:
    """A large consumer (EV charger, heat pump…) drawn apart from the rest of the home."""

    key: str
    name: str
    platform: str
    power: str | None = None
    energy: str | None = None
    kind: str = "other"
    import_price: float | None = None
    separate_meter: bool = False


# A consumer's kind guessed from its entity id, for its icon and colour (YAML ``kind:`` wins). Words are matched
# between underscores: ``_`` is a word character for ``\b``, so ``(?:^|_)`` and ``(?:_|$)`` mark their edges.
_W0, _W1 = r"(?:^|_)", r"(?:_|$)"
CONSUMER_KIND_PATTERNS = (
    (
        "ev_charger",
        re.compile(
            rf"wallbox|ev_?charger|car_?charger|charge_?point|easee|zappi|evse|ohme|pod_point|wallbe|tesla_wall"
            rf"|{_W0}(?:ev|borne|irve){_W1}"
        ),
    ),
    (
        "heat_pump",
        re.compile(
            rf"heat_?pump|w(?:ae|a)rmepumpe|daikin|altherma|aquarea|ecodan|nibe|vaillant|viessmann|stiebel"
            rf"|{_W0}(?:pac|wp){_W1}"
        ),
    ),
    ("water_heater", re.compile(rf"water_heater|boiler|cumulus|chauffe_eau|{_W0}(?:ballon|dhw){_W1}")),
    ("climate", re.compile(rf"climate|aircon|air_?con|hvac|{_W0}(?:ac|clim|climatisation){_W1}")),
)


def consumer_key(entity_id: str, taken: set[str]) -> str:
    """A key that stays with its entity: the entity's object id, made unique."""
    base = re.sub(r"[^a-z0-9_]+", "_", entity_id.partition(".")[2].lower()).strip("_") or "consumer"
    key, n = base, 2
    while key in taken:
        key, n = f"{base}_{n}", n + 1
    taken.add(key)
    return key


def consumer_kind(entity_id: str | None) -> str:
    object_id = (entity_id or "").partition(".")[2]
    return next((kind for kind, pattern in CONSUMER_KIND_PATTERNS if pattern.search(object_id)), "other")


@dataclass(slots=True)
class SourceInfo:
    """A source integration as the Settings tab shows it."""

    key: str
    name: str
    platform: str
    status: str
    url: str
    role: str
    capabilities: dict[str, str]
    entities: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Installation:
    roles: dict[str, str] = field(default_factory=dict)
    # Extra entities for a role: added for MULTI_ROLES, used as a fallback when the first one is unavailable.
    alternatives: dict[str, list[str]] = field(default_factory=dict)
    signs: dict[str, str] = field(default_factory=dict)
    strings: list[UnitSource] = field(default_factory=list)
    units: list[UnitSource] = field(default_factory=list)
    batteries: list[BatterySource] = field(default_factory=list)
    consumers: list[ConsumerSource] = field(default_factory=list)
    sources: list[SourceInfo] = field(default_factory=list)
    excluded: dict[str, str] = field(default_factory=dict)
    # What the detection could not decide alone (a BMS to attach to a battery…), shown in the Settings tab.
    suggestions: list[dict[str, Any]] = field(default_factory=list)
    # Contract and power read from Tarif EDF's price entity (``tarif_actuel_tempo_9kva_ttc``).
    tariff: dict[str, Any] = field(default_factory=dict)

    def entity_ids(self) -> set[str]:
        ids = set(self.roles.values())
        for extra in self.alternatives.values():
            ids |= set(extra)
        for u in [*self.strings, *self.units]:
            ids |= {e for e in (u.power, u.voltage, u.current) if e}
        for b in self.batteries:
            ids |= {
                e
                for e in (
                    b.soc,
                    b.power,
                    b.charge_power,
                    b.discharge_power,
                    b.soh,
                    b.cycles,
                    b.temperature,
                    b.capacity_entity,
                    b.remaining_energy,
                )
                if e
            }
            ids |= set(b.cells) | set(b.cell_temperatures)
        for c in self.consumers:
            ids |= {e for e in (c.power, c.energy) if e}
        return ids


def _first(patterns: list[re.Pattern], object_ids: dict[str, str]) -> str | None:
    for pattern in patterns:
        for object_id, entity_id in sorted(object_ids.items()):
            if pattern.search(object_id):
                return entity_id
    return None


def _all(patterns: list[re.Pattern], object_ids: dict[str, str]) -> dict[str, str]:
    """``{label: entity_id}`` of every match, the label being the pattern's first group (or the object id)."""
    found: dict[str, str] = {}
    for pattern in patterns:
        for object_id, entity_id in sorted(object_ids.items()):
            m = pattern.search(object_id)
            if m:
                found.setdefault(m.group(1) if m.groups() else object_id, entity_id)
    return found


def _units(
    spec: dict[str, list[re.Pattern]], object_ids: dict[str, str], prefix: str, system: str | None = None
) -> list[UnitSource]:
    power = _all(spec.get("power", []), object_ids)
    voltage = _all(spec.get("voltage", []), object_ids)
    current = _all(spec.get("current", []), object_ids)
    labels = sorted(set(power) | (set(voltage) & set(current)), key=lambda s: (len(s), s))
    return [
        UnitSource(f"{prefix} {label}", power.get(label), voltage.get(label), current.get(label), system=system)
        for label in labels
    ]


def _object_ids(entries: list[er.RegistryEntry]) -> dict[str, str]:
    return {e.entity_id.split(".", 1)[1]: e.entity_id for e in entries if e.domain == "sensor"}


def _apply_profile(
    profile: Profile, entries: list[er.RegistryEntry], devices: dr.DeviceRegistry, inst: Installation
) -> SourceInfo | None:
    if profile.match_device:
        kept = []
        for entry in entries:
            device = devices.async_get(entry.device_id) if entry.device_id else None
            label = " ".join(
                filter(None, [device.name if device else "", device.model if device else "", entry.entity_id])
            )
            if any(p.search(label) for p in profile.match_device):
                kept.append(entry)
        entries = kept
    object_ids = _object_ids(entries)
    if not object_ids:
        return None
    used: list[str] = []
    for role, patterns in profile.roles.items():
        entity_id = _first(patterns, object_ids)
        if not entity_id:
            continue
        if role not in inst.roles:
            inst.roles[role] = entity_id
            used.append(entity_id)
        elif role in MULTI_ROLES and entity_id not in role_entities(inst, role):
            # A second source for an added-up role (two PV arrays, two inverters): the coordinator sums the two.
            inst.alternatives.setdefault(role, []).append(entity_id)
            used.append(entity_id)
    for sign_role, sign in profile.signs.items():
        inst.signs.setdefault(sign_role, sign)
    strings = _units(profile.strings, object_ids, "String", system=profile.name)
    units = _units(profile.units, object_ids, "Panel", system=profile.name)
    inst.strings.extend(strings)
    inst.units.extend(units)
    used += [e for u in [*strings, *units] for e in (u.power, u.voltage, u.current) if e]

    if profile.battery:
        by_device: dict[str, list[er.RegistryEntry]] = {}
        for entry in entries:
            by_device.setdefault(entry.device_id or "", []).append(entry)
        for index, (device_id, device_entries) in enumerate(sorted(by_device.items())):
            ids = _object_ids(device_entries)
            soc = _first(profile.battery.get("soc", []), ids)
            if not soc:
                continue
            device = devices.async_get(device_id) if device_id else None
            battery = BatterySource(
                key=f"{profile.key}_{index}",
                name=(device.name_by_user or device.name) if device else profile.name,
                platform=profile.platform,
                soc=soc,
                power=_first(profile.battery.get("power", []), ids),
                charge_positive=profile.signs.get("battery_power", "charge_positive") == "charge_positive",
                charge_power=_first(profile.battery.get("charge_power", []), ids),
                discharge_power=_first(profile.battery.get("discharge_power", []), ids),
                capacity_entity=_first(profile.battery.get("capacity", []), ids),
                remaining_energy=_first(profile.battery.get("remaining_energy", []), ids),
                soh=_first(profile.battery.get("soh", []), ids),
                cycles=_first(profile.battery.get("cycles", []), ids),
                temperature=_first(profile.battery.get("temperature", []), ids),
                charge_energy=_first(profile.battery.get("charge_energy", []), ids),
                discharge_energy=_first(profile.battery.get("discharge_energy", []), ids),
            )
            if cells := _first(profile.battery.get("cells", []), ids):
                battery.cells = [cells]
                battery.cells_attribute = "cell_voltages"
            inst.batteries.append(battery)
            if battery.charge_power and battery.discharge_power:
                battery.power = None
            used += [
                e
                for e in (
                    battery.soc,
                    battery.power,
                    battery.charge_power,
                    battery.discharge_power,
                    battery.soh,
                    battery.cycles,
                )
                if e
            ]
    if not used:
        return None
    caps = profile.capabilities
    role = "forecast" if "forecast" in caps else "tariff" if "tariff" in caps else "meter" if "tempo" in caps else "pv"
    if profile.battery and not profile.roles:
        role = "storage"
    return SourceInfo(
        profile.key, profile.name, profile.platform, profile.status, profile.url, role, dict(profile.capabilities), used
    )


def _device_of(ent_reg: er.EntityRegistry, entity_id: str | None) -> str | None:
    entry = ent_reg.async_get(entity_id) if entity_id else None
    return entry.device_id if entry else None


def _from_energy_prefs(prefs: dict[str, Any] | None, inst: Installation, hass: HomeAssistant) -> None:
    """Roles from the Energy dashboard's preferences: the user already said which entity is what there."""
    if not prefs:
        return
    ent_reg = er.async_get(hass)
    for source in prefs.get("energy_sources", []):
        kind = source.get("type")
        if kind == "solar":
            inst.roles.setdefault("pv_energy", source["stat_energy_from"])
            if source.get("stat_rate"):
                inst.roles.setdefault("pv_power", source["stat_rate"])
        elif kind == "grid":
            if flows := source.get("flow_from"):
                inst.roles.setdefault("grid_import_energy", flows[0]["stat_energy_from"])
            if flows := source.get("flow_to"):
                inst.roles.setdefault("grid_export_energy", flows[0]["stat_energy_to"])
            for power in source.get("power") or []:
                if power.get("stat_rate"):
                    inst.roles.setdefault("grid_power", power["stat_rate"])
                    inst.signs.setdefault("grid_power", "import_positive")
        elif kind == "battery":
            _battery_from_prefs(source, inst, ent_reg)


def _battery_from_prefs(source: dict[str, Any], inst: Installation, ent_reg: er.EntityRegistry) -> None:
    """A battery of the Energy dashboard: measured in total (stat_energy_from / stat_energy_to) or, since Home
    Assistant 2026.12, per direction (from the grid, from solar, to the home, to the grid); its state of charge and
    capacity as the dashboard gives them (stat_soc, capacity, entity_capacity), else its SoC found on its device."""
    discharge = source.get("stat_energy_from") or source.get("stat_energy_to_home") or source.get("stat_energy_to_grid")
    charge = source.get("stat_energy_to") or source.get("stat_energy_from_solar") or source.get("stat_energy_from_grid")
    anchor = next((e for e in (discharge, charge, source.get("stat_soc"), source.get("stat_rate")) if e), None)
    energy_entity = ent_reg.async_get(anchor) if anchor else None
    soc = source.get("stat_soc") if str(source.get("stat_soc") or "").startswith("sensor.") else None
    if not soc and energy_entity and energy_entity.device_id:
        for entry in er.async_entries_for_device(ent_reg, energy_entity.device_id):
            if (entry.device_class or entry.original_device_class) == "battery" and entry.domain == "sensor":
                soc = entry.entity_id
                break
    # A battery a profile already found on the same device (its own SoC sensor) is not added twice (#32).
    device_id = energy_entity.device_id if energy_entity else None
    if device_id and any(_device_of(ent_reg, b.soc) == device_id for b in inst.batteries):
        return
    if soc and all(b.soc != soc for b in inst.batteries):
        capacity = source.get("capacity")
        inst.batteries.append(
            BatterySource(
                key=f"energy_{len(inst.batteries)}",
                name=str(source.get("name") or "Battery"),
                platform="energy",
                soc=soc,
                power=source.get("stat_rate"),
                charge_positive=False,
                charge_energy=charge,
                discharge_energy=discharge,
                capacity_kwh=float(capacity) if isinstance(capacity, int | float) and capacity > 0 else None,
                capacity_entity=source.get("entity_capacity"),
            )
        )


def _consumers_from_prefs(prefs: dict[str, Any] | None, inst: Installation, hass: HomeAssistant) -> None:
    """The Energy dashboard's individual devices, as large consumers. A device counted inside another one
    (``included_in_stat``) is left out: its energy is already in its parent's. The key comes from the entity, not
    from the position in the list, so that reordering the devices keeps each one's history and colour."""
    taken = {c.key for c in inst.consumers}
    for device in (prefs or {}).get("device_consumption") or []:
        energy = device.get("stat_consumption")
        if not energy or device.get("included_in_stat"):
            continue
        state = hass.states.get(energy)
        name = device.get("name") or (state.attributes.get("friendly_name") if state else None) or energy
        inst.consumers.append(
            ConsumerSource(
                key=consumer_key(energy, taken),
                name=str(name),
                platform="energy",
                power=device.get("stat_rate"),
                energy=energy,
                kind=consumer_kind(device.get("stat_rate") or energy),
            )
        )


def _merge_consumer(cfg: ConsumerConfig, inst: Installation) -> None:
    """A YAML consumer: completes the detected one with the same entity, or is added."""
    same = next(
        (c for c in inst.consumers if (cfg.energy and c.energy == cfg.energy) or (cfg.power and c.power == cfg.power)),
        None,
    )
    if same is None:
        same = ConsumerSource(key=cfg.key, name=cfg.name, platform="yaml")
        inst.consumers.append(same)
    same.key = cfg.key
    same.name = cfg.name
    same.power = cfg.power or same.power
    same.energy = cfg.energy or same.energy
    same.kind = cfg.kind if cfg.kind != "other" else consumer_kind(same.power or same.energy)
    same.import_price = cfg.import_price
    same.separate_meter = cfg.separate_meter


def role_entities(inst: Installation, role: str) -> list[str]:
    """The entities behind a role: the chosen one first, then the alternatives."""
    return [e for e in [inst.roles.get(role), *inst.alternatives.get(role, [])] if e]


def _apply_yaml(
    cfg: HubConfig, inst: Installation, all_entity_ids: list[str], platforms: dict[str, str] | None = None
) -> None:
    known = set(all_entity_ids)
    for role, ids in cfg.entities.items():
        if not ids:
            continue
        # The first entity that exists here drives the role; the others become alternatives.
        primary = next((e for e in ids if e in known), ids[0])
        inst.roles[role] = primary
        if extra := [e for e in ids if e != primary]:
            inst.alternatives[role] = extra
    if cfg.forecast:
        inst.roles["forecast_power"] = cfg.forecast[0]
    for battery_cfg in cfg.batteries:
        _merge_battery(battery_cfg, inst, all_entity_ids, platforms or {})
    for consumer_cfg in cfg.consumers:
        _merge_consumer(consumer_cfg, inst)
    for unit_cfg in cfg.strings:
        _merge_unit(unit_cfg, inst.strings)
    for unit_cfg in cfg.panels:
        _merge_unit(unit_cfg, inst.units)
    for entity_id in cfg.ignore:
        inst.excluded[entity_id] = "ignore"
    inst.roles = {r: e for r, e in inst.roles.items() if e not in inst.excluded}
    inst.alternatives = {role: [e for e in ids if e not in inst.excluded] for role, ids in inst.alternatives.items()}
    inst.alternatives = {role: ids for role, ids in inst.alternatives.items() if ids}
    inst.strings = [u for u in inst.strings if (u.power or u.voltage) not in inst.excluded]
    inst.units = [u for u in inst.units if u.power not in inst.excluded]
    inst.batteries = [b for b in inst.batteries if b.soc not in inst.excluded]
    inst.consumers = [c for c in inst.consumers if not {c.power, c.energy} & set(inst.excluded)]


def _merge_unit(cfg: UnitConfig, units: list[UnitSource]) -> None:
    """A panel / string declared by hand: renames the detected one reading the same entity, or is added."""
    same = next(
        (u for u in units if (cfg.power and u.power == cfg.power) or (cfg.voltage and u.voltage == cfg.voltage)),
        None,
    )
    unit = UnitSource(
        cfg.name,
        cfg.power,
        cfg.voltage,
        cfg.current,
        cfg.kwp,
        tilt=cfg.tilt,
        azimuth=cfg.azimuth,
        count_in_total=cfg.count_in_total,
        declared=True,
        standalone=True,
        system=cfg.system,
    )
    if same is None:
        units.append(unit)
        return
    same.name = cfg.name
    same.power = cfg.power or same.power
    same.voltage = cfg.voltage or same.voltage
    same.current = cfg.current or same.current
    same.kwp = cfg.kwp if cfg.kwp is not None else same.kwp
    same.tilt = cfg.tilt if cfg.tilt is not None else same.tilt
    same.azimuth = cfg.azimuth if cfg.azimuth is not None else same.azimuth
    same.count_in_total = cfg.count_in_total
    same.system = cfg.system if cfg.system is not None else same.system
    same.declared = True


# The installation must have produced this much (kWh, over the history kept) before an input that never did is
# taken for an unused one.
UNUSED_INPUT_MIN_KWH = 1.0


# An MPPT input reading under this voltage (V) while another reads over UNWIRED_SUNLIT_V has nothing wired to it: the
# sun is up (a wired string sits at its open-circuit voltage even at no load), this one floats near zero (#36).
UNWIRED_MAX_V = 50.0
UNWIRED_SUNLIT_V = 100.0


def unwired_strings(voltages: dict[str, float]) -> set[str]:
    """The strings with nothing wired to them, from their voltage now (name -> V): those near zero while another
    string is lit. At night every string reads near zero and none is singled out."""
    if not voltages or max(voltages.values()) < UNWIRED_SUNLIT_V:
        return set()
    return {name for name, volts in voltages.items() if volts < UNWIRED_MAX_V}


def drop_unused_units(
    inst: Installation, days: dict[str, dict[str, Any]], producing: set[str], unwired: set[str] | None = None
) -> list[str]:
    """Leave out the detected strings and panels that never produced while the installation did: an MPPT input
    with nothing wired to it (FoxESS PV2, #34) would show as a string lagging by 99 %. A unit declared by the user
    stays, and so does one producing now (``producing``: names read above zero), so that an input wired later comes
    back at the next detection. ``unwired`` (see ``unwired_strings``) that never produced are left out at once,
    without waiting for the history to build up (#36); one that did produce stays — near 0 V it is a fault (DC
    isolator off, blown fuse) the losses must show, not an unused input. Returns the names left out."""
    unwired = unwired or set()
    enough = sum(d.get("pv", 0.0) for d in days.values()) >= UNUSED_INPUT_MIN_KWH
    if not enough and not unwired:
        return []
    dropped: list[str] = []
    for attr, kind in (("strings", "strings"), ("units", "units")):
        kept = []
        for unit in getattr(inst, attr):
            produced = any((d.get(kind) or {}).get(unit.name, 0.0) > 0.01 for d in days.values())
            if unit.declared or unit.name in producing:
                kept.append(unit)
            elif not produced and (unit.name in unwired or enough):
                dropped.append(unit.name)
            else:
                kept.append(unit)
        setattr(inst, attr, kept)
    return dropped


def _merge_battery(
    cfg: BatteryConfig, inst: Installation, all_entity_ids: list[str], platforms: dict[str, str]
) -> None:
    battery = next((b for b in inst.batteries if cfg.soc and b.soc == cfg.soc), None)
    if battery is None:
        # The integration behind its sensors, not "yaml": it tells how the battery is coupled (a hybrid inverter's
        # battery declared by hand is still DC-coupled, #47).
        platform = next((platforms[e] for e in (cfg.soc, cfg.power) if e and e in platforms), "yaml")
        battery = BatterySource(key=cfg.key, name=cfg.name, platform=platform)
        inst.batteries.append(battery)
    if cfg.coupling:
        battery.coupling = cfg.coupling
    battery.key = cfg.key
    battery.name = cfg.name
    for attr in ("soc", "power", "soh", "cycles", "temperature"):
        if value := getattr(cfg, attr):
            setattr(battery, attr, value)
    if cfg.power:
        battery.charge_positive = cfg.charge_positive
    if cfg.capacity_kwh:
        battery.capacity_kwh = cfg.capacity_kwh
    if cfg.capacity:
        battery.capacity_entity = cfg.capacity
    if cfg.remaining_energy:
        battery.remaining_energy = cfg.remaining_energy
        battery.remaining_declared = True
    battery.reserve = cfg.reserve
    if cfg.cells:
        battery.cells = sorted(fnmatch.filter(all_entity_ids, cfg.cells), key=_natural)
        battery.cells_attribute = None
    if cfg.cell_temperatures:
        battery.cell_temperatures = sorted(fnmatch.filter(all_entity_ids, cfg.cell_temperatures), key=_natural)
    if cfg.cells_per_module:
        battery.cells_per_module = cfg.cells_per_module


TARIFF_ID = re.compile(r"tarif_actuel_(base|hphc|tempo)_(\d+)kva_ttc$")


def _tariff(inst: Installation) -> None:
    """The contract and power Tarif EDF was set up with, read from its price entity's object id."""
    if m := TARIFF_ID.search(inst.roles.get("tariff_price", "")):
        inst.tariff = {"contract": m.group(1), "kva": int(m.group(2))}


def _title(platform: str) -> str:
    return platform.replace("_", " ").title()


def _weather(hass: HomeAssistant, cfg: HubConfig, inst: Installation, entries: list[er.RegistryEntry]) -> None:
    """The references of the expected production found in Home Assistant: an irradiance sensor (W/m², a weather
    station's pyranometer: Ecowitt, WeatherFlow, Buienradar…) and a weather entity for the cloud cover."""
    if "irradiance" not in inst.roles:
        for entry in sorted(entries, key=lambda e: e.entity_id):
            if entry.domain == "sensor" and (entry.device_class or entry.original_device_class) == "irradiance":
                inst.roles["irradiance"] = entry.entity_id
                inst.sources.append(
                    SourceInfo(
                        "irradiance",
                        _title(entry.platform),
                        entry.platform,
                        "core",
                        "",
                        "weather",
                        {"irradiance": "provided"},
                        [entry.entity_id],
                    )
                )
                break
    weather = cfg.weather
    if weather is None:
        states = sorted(
            hass.states.async_all("weather"), key=lambda st: ("cloud_coverage" not in st.attributes, st.entity_id)
        )
        weather = states[0].entity_id if states else None
    if weather:
        inst.roles["weather"] = weather
        entry = er.async_get(hass).async_get(weather)
        platform = entry.platform if entry else "weather"
        inst.sources.append(
            SourceInfo("weather", _title(platform), platform, "core", "", "weather", {"clouds": "provided"}, [weather])
        )


def _natural(text: str) -> list[Any]:
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", text)]


def _suggest_bms(inst: Installation) -> None:
    """A BMS seen as a battery of its own while a battery has no cells: probably the same battery. Suggested only;
    the engine adds how well their charges follow each other."""
    targets = [b for b in inst.batteries if b.platform != "bms_ble" and not b.cells]
    for bms in (b for b in inst.batteries if b.platform == "bms_ble" and b.cells):
        for target in targets:
            inst.suggestions.append(
                {
                    "kind": "attach_bms",
                    "bms": bms.name,
                    "bms_key": bms.key,
                    "battery": target.name,
                    "battery_key": target.key,
                    "yaml": f"energy_hub:\n  batteries:\n    {target.key}:\n      cells: {bms.cells[0]}\n",
                }
            )


def discover(
    hass: HomeAssistant, cfg: HubConfig, prefs: dict[str, Any] | None, profiles: list[Profile]
) -> Installation:
    """The installation as Home Assistant describes it now."""
    inst = Installation()
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    entries = [e for e in ent_reg.entities.values() if not e.disabled_by and e.entity_id not in cfg.ignore]
    by_platform: dict[str, list[er.RegistryEntry]] = {}
    for entry in entries:
        by_platform.setdefault(entry.platform, []).append(entry)
    for profile in profiles:
        if profile.platform in by_platform:
            info = _apply_profile(profile, by_platform[profile.platform], dev_reg, inst)
            if info:
                inst.sources.append(info)
    _from_energy_prefs(prefs, inst, hass)
    _consumers_from_prefs(prefs, inst, hass)
    if prefs and any(s.get("type") in ("solar", "grid", "battery") for s in prefs.get("energy_sources", [])):
        inst.sources.append(SourceInfo("energy", "Energy dashboard", "energy", "core", "", "prefs", {}, []))
    all_ids = [e.entity_id for e in entries] + [s.entity_id for s in hass.states.async_all("sensor")]
    _apply_yaml(cfg, inst, sorted(set(all_ids)), {e.entity_id: e.platform for e in entries})
    _weather(hass, cfg, inst, entries)
    _tariff(inst)
    # A charge input already counted by an inverter's battery: listed as excluded for the Settings tab.
    for entry in entries:
        if entry.platform == "zendure_ha" and entry.entity_id.endswith("ac_input") and inst.roles.get("pv_power"):
            inst.excluded.setdefault(entry.entity_id, "double_count")
    _suggest_bms(inst)
    _LOGGER.debug("Energy Hub installation: %s", inst)
    return inst
