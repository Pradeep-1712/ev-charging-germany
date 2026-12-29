# EV charging in Germany: where you live decides how good your charging is

Final project for *Python for Data Analysis & Visualization* (winter semester 2026/27).

The project looks at 120,108 public charging stations in Germany from the view of an EV driver:
where they are, how fast they are, who runs them and whether you can pay by card.

## Main findings

- Cities have more charging points per resident than rural districts (28.8 against 24.5 per 10,000), but fewer **fast** ones (5.9 against 7.4).
- The ten biggest cities all have fewer fast points per resident than Germany as a whole.
- Large operators choose a speed. Of the 20 largest, 7 are almost only fast and 12 almost only normal.
- About 98% of new fast stations take credit or debit cards, but only about a quarter of new normal ones.

## Files

| File | What it does |
|---|---|
| `01_prepare_data.ipynb` | Cleans the charging register and joins it with the population of the 400 districts |
| `02_analysis.ipynb` | First look at the data, then 11 questions, each with a chart and an answer |
| `data/` | The two original files and the two cleaned tables |

GitHub does not show the interactive Plotly charts. To see them, run the notebooks as described below.

## Run it yourself

The project was made with Python 3.14.

```bash
pip install -r requirements.txt
jupyter notebook
```

Run `01_prepare_data.ipynb` first, then `02_analysis.ipynb`. The cleaned tables are included, so the second notebook also works alone.

## Data sources

| Data | Source | Date |
|---|---|---|
| Charging stations | [Bundesnetzagentur, Ladesäulenregister](https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/start.html), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 8 December 2026 |
| Population and area of districts | [Statistisches Bundesamt (Destatis), GV-ISys](https://www.destatis.de/DE/Themen/Laender-Regionen/Regionales/Gemeindeverzeichnis/_inhalt.html) | 31 December 2024 |

The data was changed: repeated stations were removed, columns renamed, wrong coordinates left empty and the two sources joined.

## Words used

- **Station:** one charging unit. **Charging point:** one place to plug in a car.
- **Normal:** up to 22 kW. **Fast:** more than 22 kW. **Very fast:** 150 kW or more.
- **City:** an independent city (*kreisfreie Stadt*). **Rural:** all other districts.
