"""Decision rules. Pure functions, so they can be tested without hardware."""
from config import *


def store_energy_j(t_store):
    """Usable heat in tank C, above the minimum useful temperature."""
    return max(t_store - T_STORE_MIN_C, 0.0) * TANK_KG * CP


def seconds_to_ready(t_backup):
    """Time for tank B to reach target, whether or not it is already heating."""
    net_w = HEATER_W - LOSS_W_PER_K * (T_TARGET_C - AMBIENT_C)
    need_j = max(T_TARGET_C - t_backup, 0.0) * TANK_KG * CP
    return need_j / net_w if net_w > 0 else float("inf")


def backup_heat_on(t_store, t_backup, demand_w, tripped=False):
    """Store-aware warm-standby rule (runs every 60 s).

    Heat the backup only if the stored heat cannot cover demand until the backup
    would be ready from its current temperature. After a duty trip the backup
    heats at full power until it is ready.
    """
    if tripped:
        return t_backup < T_TARGET_C
    need = demand_w * seconds_to_ready(t_backup) * BACKUP_MARGIN
    return need > store_energy_j(t_store)


def charge_store_on(t_store, surplus_w):
    """Hourly scheduler placeholder: charge tank C when there is surplus solar power.

    The prototype replaces this with a 24 h forecast plus linear-programming schedule.
    """
    return surplus_w >= HEATER_W and t_store < T_STORE_FULL_C
