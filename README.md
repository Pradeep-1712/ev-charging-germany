# EV charging in Germany: where you live decides how good your charging is

**Open the dashboard: [ev-charging-germany.streamlit.app](https://ev-charging-germany.streamlit.app)**

Final project for *Python for Data Analysis & Visualization* (winter semester 2026/27).

The project looks at 120,108 public charging stations in Germany from the view of an EV driver:
where they are, how fast they are, who runs them and whether you can pay by card.

## Main findings

- Cities have more charging points per resident than rural districts (28.8 against 24.5 per 10,000), but fewer **fast** ones (5.9 against 7.4).
- The ten biggest cities all have fewer fast points per resident than Germany as a whole.
- Large operators choose a speed. Of the 20 largest, 7 are almost only fast and 12 almost only normal.
- About 98% of new fast stations take credit or debit cards, but only about a quarter of new normal ones.

## Dashboard

A Streamlit app with three pages. Each page answers one question of an EV driver:

| Page | What you see | Filters |
|---|---|---|
| **How good is charging where you live?** | Normal and fast charging points per resident, compared with other districts, and a map | State, district, comparison group, speed on the map |
| **Who runs the stations near you?** | The ten largest operators and how much the district depends on one company | State, district, charging speed |
| **Can you pay by card?** | Card payment at new stations since 2022, and in the ten biggest places | State, city or rural |

## Files

| File | What it does |
|---|---|
| `01_prepare_data.ipynb` | Cleans the charging register and joins it with the population of the 400 districts |
| `02_analysis.ipynb` | First look at the data, then 11 questions, each with a chart and an answer |
| `app.py` | Starts the dashboard and its navigation |
| `app_pages/` | The three pages of the dashboard |
| `utils.py` | Data loading, filters and chart style that the pages share |
| `.streamlit/config.toml` | Colours of the dashboard |
| `data/` | The two original files and the two cleaned tables |

GitHub does not show the interactive Plotly charts. To see them, run the notebooks as described below.

## Run it yourself

The project was made with Python 3.14.

```bash
pip install -r requirements.txt
```

**Dashboard:**

```bash
streamlit run app.py
```

**Notebooks:**

```bash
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
