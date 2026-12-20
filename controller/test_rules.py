import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import rules, safety
from config import *


def test_backup_stays_cold_when_store_is_full():
    assert not rules.backup_heat_on(T_STORE_FULL_C, T_TARGET_C, DEMAND_W)


def test_backup_heats_when_store_is_empty():
    assert rules.backup_heat_on(T_STORE_MIN_C, 40.0, DEMAND_W)


def test_trip_forces_backup_on_until_ready():
    assert rules.backup_heat_on(T_STORE_FULL_C, 50.0, DEMAND_W, tripped=True)
    assert not rules.backup_heat_on(T_STORE_FULL_C, T_TARGET_C, DEMAND_W, tripped=True)


def test_safety_cuts_hot_or_blind_heaters():
    out = safety.apply_limits({"A": True, "B": True, "C": True},
                              {"A": 71.0, "B": 50.0, "C": None},
                              {"A": True, "B": True, "C": False})
    assert out == {"A": False, "B": True, "C": False}
