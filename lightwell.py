"""Development-only local automation simulator. Not a Matter implementation."""
from dataclasses import dataclass
from datetime import datetime, time
from typing import Mapping, Protocol

@dataclass(frozen=True)
class LightState:
    on: bool
    level: int
    rgb: tuple[int,int,int]

    def __post_init__(self):
        if type(self.on) is not bool or type(self.level) is not int or not 0 <= self.level <= 100:
            raise ValueError("Expected on/off and a brightness from 0 to 100.")
        if not isinstance(self.rgb, tuple) or len(self.rgb) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in self.rgb):
            raise ValueError("Expected three color components from 0 to 255.")

class LightTransport(Protocol):
    def set_state(self, device: str, state: LightState) -> None: ...

class SimulatedLights:
    def __init__(self, *devices: str):
        if not devices or any(not isinstance(d, str) or not d for d in devices):
            raise ValueError("Provide at least one simulation device ID.")
        self.states = {device: LightState(False, 0, (0,0,0)) for device in devices}
        self.offline_devices: set[str] = set()

    def set_state(self, device, state):
        if device in self.offline_devices:
            raise ConnectionError("simulated device unreachable")
        self.states[device] = state

@dataclass(frozen=True)
class Schedule:
    name: str
    at: time
    scene: str

class Controller:
    def __init__(self, transport: LightTransport, devices: set[str]):
        self.transport = transport
        self.devices = frozenset(devices)
        self.scenes: dict[str, dict[str, LightState]] = {}
        self.rules: dict[str, Schedule] = {}
        self._ran: dict[str, object] = {}

    def add_scene(self, name: str, desired: Mapping[str, LightState]):
        if not name or not desired or not set(desired) <= self.devices or not all(isinstance(s, LightState) for s in desired.values()):
            raise ValueError("Scene needs a name and valid states for known devices.")
        self.scenes[name] = dict(desired)

    def apply(self, name: str) -> dict[str, str]:
        results = {}
        for device, desired in self.scenes[name].items():
            try:
                self.transport.set_state(device, desired)
                results[device] = "applied"
            except (TimeoutError, ConnectionError):
                results[device] = "unreachable"
        return results

    def add_schedule(self, rule: Schedule):
        if not rule.name or rule.name in self.rules or rule.scene not in self.scenes or rule.at.tzinfo is not None or rule.at.second or rule.at.microsecond:
            raise ValueError("Schedule needs a unique name, existing scene, and local hour and minute.")
        self.rules[rule.name] = rule

    def run_due(self, local_now: datetime) -> dict[str, dict[str, str]]:
        if local_now.utcoffset() is None:
            raise ValueError("Pass the observed local time with offset.")
        result = {}
        for rule in self.rules.values():
            if (rule.at.hour, rule.at.minute) != (local_now.hour, local_now.minute) or self._ran.get(rule.name) == local_now.date():
                continue
            result[rule.name] = self.apply(rule.scene)
            self._ran[rule.name] = local_now.date()
        return result
