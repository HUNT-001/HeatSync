"""Simple lumped model of the three tanks, for simulation mode and tests."""
from config import *


class Tanks:
    def __init__(self):
        self.t = {"A": T_TARGET_C, "B": 50.0, "C": T_STORE_FULL_C - 5.0}
        self.duty_ok = True

    def step(self, heaters, demand_w, dt=DT_S):
        """Before the trip tank A carries the load. After it, tank C does until
        tank B is at target, then tank B does."""
        if self.duty_ok:
            carrier = "A"
        else:
            carrier = "B" if self.t["B"] >= T_TARGET_C - 0.5 else "C"
        for k in self.t:
            p = HEATER_W if heaters.get(k) else 0.0
            loss = LOSS_W_PER_K * (self.t[k] - AMBIENT_C)
            draw = demand_w if k == carrier else 0.0
            self.t[k] += (p - loss - draw) * dt / (TANK_KG * CP)
        return carrier
