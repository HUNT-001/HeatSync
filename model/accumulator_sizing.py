"""Accumulator sizing: flash steam from a 10 barg store discharged to 6 barg."""
import math
hfg=(1999.9+2065.8)/2          # kJ/kg, mean latent heat over the band (steam tables)
frac=1-math.exp(-(781.2-697.1)/hfg)   # hf at 10 barg (11 bara) and 6 barg (7 bara)
kgm3=frac*881.8                # kg steam per m3 of water
print("flash steam kg per m3 water:", round(kgm3, 1))
for m in (5, 10, 15, 30):
    s = 5000*m/60              # kg steam for a 5 t/h plant over m minutes
    w = s/kgm3
    print(m, "min:", round(s), "kg steam,", round(w, 1), "m3 water,", round(w/0.85, 1), "m3 vessel")
