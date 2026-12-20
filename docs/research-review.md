> **Note:** written before the simulation was run. The simulation later showed that a forecast-based backup advisor does not beat a simple store-aware rule (about 6% gain at most), so the final concept uses the simple rule for the backup and forecasting for scheduling solar into the heat store. See the README.

# ThermoReserve: research review and gaps

The broad idea, sizing a heat reserve from forecast uncertainty, is already published in parts and cannot be claimed as new. A narrower version still looks open: a low-cost controller that tells a small steam plant, hour by hour, whether its standby boiler can safely go cold, given demand uncertainty, the heat in store and the chance of a boiler trip. None of the work found here combines those pieces and tests them on hardware.

## What is already done

**Heat scheduling under uncertain demand is established.** The closest match is a preprint on a Danish industrial electric boiler with 60 MWh of heat storage and a gas backup. It schedules against forecast error and cuts unmet heat by about 40% compared with a plain forecast-based schedule ([Quattrociocchi 2026](https://doi.org/10.48550/arXiv.2602.17239)). It is simulation only, hourly, and does not consider equipment failure. Scenario-based scheduling has also been applied to a five-boiler chemical plant, with a ±15% demand deviation and a test period in which one boiler is unavailable ([Rahimi-Adli 2021](https://doi.org/10.3390/en14217213) (not read in full)). Scenarios learned from data have been used to run a hot-water store between industrial plants ([Thombre 2020](https://doi.org/10.3390/pr8020194) (not read in full)).

**Boiler trips have been studied mainly as a design problem.** One study of a refinery and petrochemical site simulated random boiler failures and found that sizing for one boiler offline per site was the cheapest highly resilient option ([Bungener 2016](https://doi.org/10.3389/fenrg.2016.00001)). It uses daily averages, concerns which boilers to buy, and includes no heat storage. Reliability-based steam system design goes back further ([Sun 2015](https://doi.org/10.1016/j.applthermaleng.2014.11.076) (not read in full)).

**Self-correcting reserves exist in the power sector.** A recent preprint updates electricity reserve requirements as outcomes arrive and reports about 90% coverage on Texas grid data ([Costilla-Enriquez 2026](https://doi.org/10.48550/arXiv.2610.16075) (not read in full)). Moving this method to steam is an application, not a new algorithm.

**Predictive control of steam networks and biomass boilers is also taken.** Published work covers the flexibility stored in steam networks ([Cantu Rodriguez 2025](https://doi.org/10.1016/j.cpes.2025.07.004) (not read in full)) and varying biomass properties ([Zlatkovikj 2022](https://doi.org/10.1016/j.jprocont.2022.05.005) (not read in full)).

## What Thermax already sells

UltraPac-i is a biomass boiler that responds to fuel quality, ambient conditions and process demand, with reported pilot fuel savings of up to 10%. EDGE Live includes a utility and energy management system, and Thermax says it has managed load distribution across multiple boilers. The public pages read here do not mention heat storage or trip reserve, but that does not show that Thermax lacks them.

## Gaps

| Gap | Evidence | Strength |
|---|---|---|
| Demand uncertainty, trip risk and stored heat handled together in live operation | The closest storage paper ignores failures; the failure paper ignores storage | Good, within the work found |
| An hourly decision on whether the standby boiler must stay hot | No paper found frames the output this way | Moderate; needs a deeper search |
| Reserve that corrects itself as steam demand drifts | Shown for electricity, not found for steam | Moderate |
| Hardware test on low-cost controllers | The closest paper is simulation only | Moderate |
| Suitability for small Indian plants | Studied sites are large European ones | Good, but needs Indian plant data |

## Weak points in our concept

**Storage cannot carry a plant through a long trip.** For a 5 t/h steam load and an accumulator falling from 10 to 6 barg, a simple flash-steam estimate gives:

| Cover needed | Steam | Vessel size |
|---|---|---|
| 5 min | 417 kg | about 14 m³ |
| 10 min | 833 kg | about 27 m³ |
| 30 min | 2,500 kg | about 82 m³ |

So storage should only bridge the minutes until a fast gas or oil boiler starts. The estimate assumes a vessel 85% full of water, full loss of supply and no heat losses.

**The size of the prize is unknown.** No figure was found for the fuel Indian plants spend on hot standby. If standby use is small, savings will be small.

**Solar is secondary.** It adds cost and complexity and does not support the core claim. It should be an optional heat source.

**Hot water is not steam.** The rig can validate the controller, sensing and trip response, but not steam accumulator physics.

## Why it matters in India

A 2025 iFOREST report counts about 45,200 process and cogeneration boilers, emitting about 182 million tonnes of CO2 a year, roughly 7% of national greenhouse gas emissions. Their average age is 18 years. Among approved packaged boilers, about 79% of the market is below 10 t/h, the size this concept targets.

## Recommended concept

ThermoReserve becomes a standby-boiler advisor. Every few minutes it answers one question: can the second boiler go cold now? It says yes only when stored heat covers worst-case demand until backup starts.

The main measure is standby hours avoided at the same steam reliability, compared with an always-hot standby and a fixed-reserve rule. Fuel, CO2 and unmet steam follow from that.

The idea should be dropped or changed if the simulation shows little standby saving at equal reliability, or if a fixed reserve performs as well.

Coverage: The papers I read came to me as an automatic summary of their full text, not the text itself, so check an exact number against the paper before you reuse it. This was a web search without a patent search or a paper database, so "not found" is not proof of novelty. Preprints from the last few weeks may be missing; I can search arXiv directly if you need them.

## Other sources

- Thermax UltraPac-i: https://www.indianchemicalnews.com/general/thermax-launches-intelligent-boiler-range-as-it-targets-10-fuel-savings-32210
- Thermax EDGE Live: https://www.thermaxglobal.com/digital
- Thermax multi-boiler load distribution: https://www.thermalcontrolmagazine.com/energy-efficiency/thermax-powers-industrial-efficiency-with-ai-enabled-predictive-maintenance/
- iFOREST boiler report coverage: https://www.theweek.in/wire-updates/national/2025/05/14/del69-env-boilers-report.html
- Packaged boiler size split: https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/mar/doc202431316801.pdf
