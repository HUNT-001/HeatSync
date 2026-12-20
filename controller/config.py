"""Rig constants. Tanks hold 1 L of water; heaters are 25 W cartridges on 12 V."""
TANK_KG = 1.0
CP = 4186.0            # J/(kg K)
HEATER_W = 25.0
LOSS_W_PER_K = 0.12    # insulated flask, assumed; calibrate on the rig
AMBIENT_C = 28.0
T_TARGET_C = 65.0      # tank B (backup) ready temperature
T_STORE_FULL_C = 65.0  # tank C full
T_STORE_MIN_C = 45.0   # tank C is empty below this (no longer useful heat)
T_HARD_LIMIT_C = 70.0  # heaters cut off at or above this, whatever the software says
DEMAND_W = 18.0        # fan speed that plays the factory heat demand (must stay below heater power minus losses)
BACKUP_MARGIN = 1.3   # safety factor on the heat the store must cover
DT_S = 60              # backup rule period
