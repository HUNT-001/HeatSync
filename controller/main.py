"""HeatSync rig controller. Default is simulation mode; --hw drives real hardware.

    python controller/main.py --minutes 240 --trip-at 60
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from config import *
import rules
import safety
from plant import Tanks


def solar_surplus_w(minute):
    """Emulated solar profile (replace with a recorded profile on the rig)."""
    h = (minute / 60.0) % 24
    return 0.0 if h < 6 or h > 18 else 60.0 * (1 - abs(h - 12) / 6.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, default=240)
    ap.add_argument("--trip-at", type=int, default=60, help="minute at which duty tank A trips")
    ap.add_argument("--start-hour", type=float, default=20.0)
    ap.add_argument("--hw", action="store_true", help="use GPIO, DS18B20 and INA219 (Raspberry Pi only)")
    a = ap.parse_args()
    if a.hw:
        raise SystemExit("Hardware mode is not implemented yet; see controller/README.md")

    plant = Tanks()
    short = 0
    print("min  tA   tB   tC   heaters  store_kJ  demand_W  event")
    for m in range(a.minutes):
        if m == a.trip_at:
            plant.duty_ok = False
        demand = DEMAND_W
        temps = dict(plant.t)
        cmds = {
            "A": plant.duty_ok and temps["A"] < T_TARGET_C,
            "B": rules.backup_heat_on(temps["C"], temps["B"], demand, tripped=not plant.duty_ok),
            "C": rules.charge_store_on(temps["C"], solar_surplus_w(m + a.start_hour * 60)),
        }
        cmds = safety.apply_limits(cmds, temps, {k: True for k in temps})
        carrier = plant.step(cmds, demand)
        event = "" if plant.duty_ok else f"load on tank {carrier}"
        if not plant.duty_ok and carrier == "C" and plant.t["C"] < T_STORE_MIN_C:
            short += 1
        if m % 10 == 0:
            heaters = "".join(k for k, v in cmds.items() if v) or "-"
            print(f"{m:3d} {temps['A']:4.0f} {temps['B']:4.0f} {temps['C']:4.0f}  {heaters:7s}  "
                  f"{rules.store_energy_j(temps['C'])/1000:7.1f}  {demand:7.1f}  {event}")
    print(f"minutes with unmet demand after the trip: {short}")


if __name__ == "__main__":
    main()
