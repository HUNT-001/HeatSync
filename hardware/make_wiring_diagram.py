"""Draws hardware/wiring_diagram.png and .svg (matplotlib only)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RED, BLK, BLU, GRN, ORG = "#c62828", "#222222", "#1565c0", "#2e7d32", "#ef6c00"
fig, ax = plt.subplots(figsize=(13.4, 8.0))
ax.set_xlim(0, 13.4); ax.set_ylim(0, 8.0); ax.axis("off")


def box(x, y, w, h, text, fc="#f5f5f5", ec=BLK, fs=10, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal")


def wire(pts, c, lw=1.8, ls="-"):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=lw, ls=ls, solid_capstyle="round")


def lab(x, y, t, c=BLK, fs=8.5, ha="center"):
    ax.text(x, y, t, color=c, fontsize=fs, ha=ha, va="center")


ax.text(0.2, 7.7, "HeatSync 12 V bench rig: wiring", fontsize=15, fontweight="bold", va="center")
ax.text(0.2, 7.35, "12 V power (red), switched ground (black), 3.3 V logic (blue), sensors (green). All low voltage, tanks below 70 °C.", fontsize=9, va="center", color="#555")

# supply side
box(0.3, 4.3, 1.9, 1.5, "12 V 10 A\nSMPS\n(mains in, fused)", "#ffebee", RED, 10.5, True)
box(0.3, 2.0, 1.9, 0.9, "5 V buck\nconverter", "#ffebee", RED, 10)
wire([(1.25, 4.3), (1.25, 2.9)], RED)
wire([(2.2, 2.45), (3.6, 2.45)], RED); lab(2.9, 2.62, "5 V to Pi", RED, 8)
# Pi
box(3.6, 1.4, 2.7, 4.4, "", "#e8f5e9", GRN)
lab(4.95, 5.55, "Raspberry Pi 4", fs=12)
pins = [("GPIO2/3  I2C (INA219)", 5.0), ("GPIO17  heater A", 4.4), ("GPIO27  heater B", 3.8), ("GPIO22  heater C", 3.2),
        ("GPIO23  fan", 2.6), ("GPIO24  trip button", 2.0), ("GPIO4  1-Wire sensors", 1.65)]
for t, y in pins:
    lab(3.72, y, t, fs=8.5, ha="left")
# INA219 on the 12 V rail
box(3.9, 6.25, 2.1, 0.7, "INA219  (I2C 0x40)", "#e8f5e9", GRN, 9)
wire([(4.95, 6.25), (4.95, 5.8)], BLU, 1.4); lab(5.05, 6.02, "SDA, SCL", BLU, 8, "left")
wire([(2.2, 5.5), (3.0, 5.5), (3.0, 6.6), (3.9, 6.6)], RED, 2.4)
wire([(6.0, 6.6), (13.0, 6.6), (13.0, 2.6)], RED, 2.4)
lab(9.5, 6.8, "12 V rail (current measured by the INA219 shunt)", RED, 8.5)
# loads: Pi pin -> MOSFET -> load -> fuse -> cut-out -> 12 V bus
rows = [("Heater A  25 W\n(duty tank)", 4.4), ("Heater B  25 W\n(backup tank)", 3.8), ("Heater C  25 W\n(heat store)", 3.2), ("Fan 12 V\n(heat demand)", 2.6)]
for n, y in rows:
    wire([(6.3, y), (7.0, y)], BLU, 1.4)
    box(7.0, y - 0.23, 1.4, 0.46, "MOSFET module", "#e3f2fd", BLU, 8)
    wire([(8.4, y), (9.0, y)], BLK)
    box(9.0, y - 0.25, 1.5, 0.5, n, "#fff3e0", ORG, 7.5)
    if "Fan" in n:
        wire([(10.5, y), (13.0, y)], RED)
    else:
        wire([(10.5, y), (10.9, y)], RED)
        box(10.9, y - 0.2, 0.7, 0.4, "fuse", "#fff8e1", ORG, 8)
        wire([(11.6, y), (11.9, y)], RED)
        box(11.9, y - 0.2, 0.9, 0.4, "cut-out", "#fff8e1", ORG, 8)
        wire([(12.8, y), (13.0, y)], RED)
lab(7.0, 5.0, "low-side switching: each MOSFET connects its load's return to ground", BLK, 8, "left")
# sensors
wire([(6.3, 1.65), (6.7, 1.65), (6.7, 1.2), (10.6, 1.2)], GRN, 1.6)
for i, t in enumerate(["DS18B20\ntank A", "DS18B20\ntank B", "DS18B20\ntank C"]):
    x = 6.9 + i * 1.55
    box(x, 0.3, 1.3, 0.7, t, "#e8f5e9", GRN, 8.5)
    wire([(x + 0.65, 1.2), (x + 0.65, 1.0)], GRN, 1.2)
lab(8.9, 1.45, "one 1-Wire bus, 4.7 kΩ pull-up to 3.3 V", GRN, 8.5)
# trip button
wire([(6.3, 2.0), (12.5, 2.0), (12.5, 1.0)], BLU, 1.2, "--")
box(11.8, 0.3, 1.4, 0.7, "TRIP button\n(to ground)", "#fce4ec", RED, 8.5)
lab(9.4, 2.13, "GPIO24, internal pull-up", BLU, 8)
lab(0.3, 1.2, "All grounds common: SMPS, Pi,\nMOSFET modules, sensors.", BLK, 8.5, "left")
lab(0.3, 0.5, "Tanks: A duty, B backup, C heat store.", BLK, 8.5, "left")
fig.savefig("hardware/wiring_diagram.png", dpi=150, bbox_inches="tight", facecolor="white")
fig.savefig("hardware/wiring_diagram.svg", bbox_inches="tight", facecolor="white")
