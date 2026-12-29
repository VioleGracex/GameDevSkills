"""Shared joint ROM table (joint_rom.json beside this file). pose(group, key) -> value inside normal active ROM,
limit(group, key) -> hard stop or tolerance. Lists come back as tuples. Sources are listed in the json."""
import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "joint_rom.json"), encoding="utf-8"))
def _v(x): return tuple(x) if isinstance(x, list) else x
def pose(group, key): return _v(_D[group]["pose"][key])
def limit(group, key): return _v(_D[group]["limit"][key])
def table(): return _D
