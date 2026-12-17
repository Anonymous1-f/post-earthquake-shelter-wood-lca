# Wood-based alternatives to steel containers for post-earthquake temporary shelter in Türkiye

Code and processed data for a probabilistic carbon and resource assessment of five temporary
shelter typologies (steel container, light timber frame, CLT, glulam post-and-beam, timber–sandwich
hybrid) using open data: ÖKOBAUDAT, FAOSTAT, OGM forestry statistics, USGS earthquake catalogue, NASA POWER
and AFAD. Scenarios: the observed 2023 deployment in Hatay and three hub provinces (Muğla, Bolu,
Balıkesir) selected by a screening of wood production and historical seismicity, with climate and
supply distance crossed in a full grid.

Authors: withheld for double-blind review.

## Structure
```
download_data.py      fetches NASA POWER, USGS and FAOSTAT, prints instructions for the rest
src/check_inputs.py   reports which raw inputs are present
src/boq.py            parametric bill of quantities, U-values (EN ISO 6946), stored CO2 (EN 16449)
src/data_io.py        loaders for ÖKOBAUDAT, NASA POWER, FAOSTAT; degree-days (Eurostat definition)
src/model.py          Monte Carlo life cycle model and Sobol analysis (SALib)
src/screening.py      province screening (wood production x seismicity, 18 specifications)
src/run_analysis.py   full analysis (4 scenarios, climate-by-supply grid), writes data/processed/
src/sensitivity.py     robustness checks: container steel mass, particleboard instead of OSB, GWP-total, log recovery
src/supply.py         wood demand versus national and hub-province production
src/make_figures.py   article figures
src/fig1_method_flow.py, src/style.py   figures
tests/                mechanical test of the engine with synthetic placeholder numbers
```

## Reproduce
```
pip install -r requirements.txt
python download_data.py          # then complete the manual downloads it lists
python src/check_inputs.py
python src/boq.py
python src/screening.py
python src/run_analysis.py
python src/supply.py
python src/sensitivity.py
python src/make_figures.py
```
Raw data are not redistributed here; they are available from the original providers.
