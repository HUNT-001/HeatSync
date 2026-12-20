# HeatSync: ThermoReserve

Thermax InnoMax 2.0, Theme 2 (Energy Security). Team HeatSync, Amrita Vishwa Vidyapeetham, Coimbatore.

**ThermoReserve** is an AI energy manager for factory heat. It stores surplus solar as heat in a steam store and keeps the backup boiler only as warm as needed, instead of burning fuel on an always-hot standby.

![Trip waveforms](assets/trip_waveforms.gif)

## Idea in brief
1. **Store solar as heat.** Forecasts of solar output and heat demand feed a 24 h scheduler (re-solved hourly) that charges the heat store when surplus power is available.
2. **Size the backup.** Every minute the controller checks whether the stored heat covers demand until the backup boiler is ready, and heats the backup only while it does not.

The attendant and the burner-management interlocks always keep final control.

## Simulation result (synthetic data)
For a 5 t/h plant with a 30-minute fire-tube backup at 5% shortfall risk, standby fuel as a share of an always-hot backup:

| Store size | Fixed warm setpoint | ThermoReserve store rule |
|---|---|---|
| 900 kg | 73% | 61% |
| 1,800 kg | 31% | 23% |

A forecast-based advisor did not beat the simple store-aware rule by more than about 6%, so forecasting is used to schedule solar into the store rather than to decide the backup. Savings figures use synthetic demand and an assumed standby loss of 2.5% of rated input; they are simulated estimates until calibrated with plant data.

## Prototype
Low-cost 12 V bench rig: one Raspberry Pi 4, three insulated 1 L tanks (duty boiler, backup boiler, heat store) with 12 V heaters, DS18B20 sensors, MOSFET switching, thermal cut-outs, one INA219 power sensor. Solar is emulated with a recorded profile. Estimated cost about ₹8,800 (about ₹4,800 if a Pi is reused). Everything stays low voltage and below 70 °C. Wiring: `hardware/wiring_diagram.png`.

![Rig](assets/bench_rig_12v.gif)

## Reproduce
```
pip install -r requirements.txt
python model/standby_sim.py        # about 1 minute; fixed seeds, writes results/standby_results.csv
python model/accumulator_sizing.py # steam store sizing
```
The run reproduces the committed `results/standby_results.csv` exactly.

## Contents
- `controller/`: rule-based rig controller (simulation mode, tests, safety layer)
- `hardware/`: wiring diagram, bill of materials (`bom.csv`) and the script that draws the diagram
- `docs/research-review.md`: literature and patent gap analysis
- `model/standby_sim.py`: minute-step simulation of the standby policies, with the trip test
- `model/accumulator_sizing.py`: flash-steam store sizing
- `results/`: results table (`standby_results.csv`, 3 standby-loss cases), chart data and comparison figure
- `docs/HeatSync_Amrita.pptx`: the idea-submission deck
- `assets/`: animations used in the deck

## Team
Ketaki (team lead), Pavan, Akalya, Ateeq, all EEE. Faculty mentor: Sivraj P, Dept. of EEE.
