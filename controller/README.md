# Controller

Rule-based controller for the 12 V bench rig. Runs in simulation mode on any computer:

    python controller/main.py --minutes 240 --trip-at 60

It prints tank temperatures, heater commands and stored heat every 10 minutes, then the number of minutes with unmet demand after the duty tank trips.

- `rules.py`: backup rule (every 60 s) and a placeholder store-charging rule (hourly scheduler stub)
- `safety.py`: independent safety layer: heaters forced off at 70 C or on a bad sensor reading
- `plant.py`: lumped model of the three tanks, for simulation mode
- `config.py`: rig constants (heater power, loss coefficient, limits)

Status: simulation mode only. Hardware mode (GPIO, DS18B20, INA219) is not written yet, and the tank loss coefficient and the safety margin are assumptions to calibrate on the rig. The 24 h forecast and linear-programming scheduler replace the store-charging stub in the prototype phase. Pin map: `hardware/wiring_diagram.png`.
