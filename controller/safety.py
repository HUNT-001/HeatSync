"""Independent safety layer. Applied last, so it overrides every other rule."""
from config import T_HARD_LIMIT_C


def apply_limits(cmds, temps, sensor_ok):
    """cmds, temps: dict keyed by 'A', 'B', 'C'. Returns heater commands that are safe.

    A heater is forced off at or above the hard limit, or when its sensor reads
    nothing or something implausible. The thermal cut-out on the rig is a second,
    hardware-only layer behind this one.
    """
    safe = {}
    for k, on in cmds.items():
        t = temps.get(k)
        ok = sensor_ok.get(k, False) and t is not None and -5.0 < t < 120.0
        safe[k] = bool(on and ok and t < T_HARD_LIMIT_C)
    return safe
