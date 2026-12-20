# NASA ELT Pipeline

ELT pipeline for exoplanets and near-Earth asteroids: NASA APIs → JSON → DuckDB → dbt marts → Streamlit.

![Streamlit app, Planets tab](docs/app-exoplaneten.png)

The app reads the finished database `data/warehouse/space/space.duckdb`. The repository is enough to open the app. A NASA API key is not required.

## Start the app

Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\streamlit.exe run app.py
```

On Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app has two sections:

- **Exoplanets:** discoveries by year and method, size classes, observatories, planets by orbital period and radius plus a sky map, and candidates with an Earth-like radius and temperature.
- **Asteroids:** approaches per day, distance and diameter, potentially hazardous approaches, and orbit classes from the first five catalog pages.

## Pipeline

```
NASA Exoplanet Archive          NASA NeoWs
        │                            │
        ▼                            ▼
 extract_exoplanets.py        extract_asteroids.py
        │                      Feed + Browse
        ▼                            ▼
 load_exoplanets.py            load_asteroids.py
        │                            │
        └────────────┬───────────────┘
                     ▼
              DuckDB bronze
                     │
                     ▼
              dbt staging (views)
                     │
                     ▼
              dbt marts (tables)
                     │
                     ▼
                 Streamlit
```

| Step | Files |
| --- | --- |
| Extract | `src/extract_exoplanets.py`, `src/extract_asteroids.py` |
| Load | `src/load_exoplanets.py`, `src/load_asteroids.py` |
| Transform | `dbt/models/staging/`, `dbt/models/marts/` |
| App | `app.py` |

**Exoplanets.** One request loads the current catalog. The load writes one bronze row per planet.

**Asteroids.** The feed returns close approaches from 5 November 2026 through 31 December 2027, in windows of at most seven days. Locally, `feed_state.json` stores the next start date, so later extracts continue from there. Browse loads five catalog pages and shows pagination. The orbit classes come from that catalog sample, not from the close approaches.

Staging cleans the JSON fields. The marts are the tables the app queries. `dbt test` checks unique planet names and required fields, among other things.

Raw data is not in the repository. Of the data, only the warehouse file is committed, so the app can start without an extract and without an API key.

## GitHub Actions

- **CI** on push and pull request: installs the dependencies and compiles the Python files.
- **Pipeline** manually or every Monday at 06:00 UTC: extract, load, `dbt run`, `dbt test`. The key comes from the repository secret `NASA_API_KEY`. The new database is uploaded as the `space-duckdb` artifact. The file in the repository stays at the last committed version.

## Data sources

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/), table `pscomppars`
- [NASA NeoWs](https://api.nasa.gov/), Feed and Browse
