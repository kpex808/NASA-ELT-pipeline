# NASA ELT Pipeline

ELT-Pipeline für Exoplaneten und erdnahe Asteroiden: NASA-APIs → JSON → DuckDB → dbt-Marts → Streamlit.

![Streamlit-App, Tab Planeten](docs/app-exoplaneten.png)

Die App liest die fertige Datenbank `data/warehouse/space/space.duckdb`. Zum Anschauen reicht das Repo, ein NASA-API-Key ist dafür nicht nötig.

## App starten

Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\streamlit.exe run app.py
```

Unter Linux oder macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

In der App gibt es zwei Bereiche:

- **Exoplaneten:** Entdeckungen nach Jahr und Methode, Größenklassen, Observatorien, Planeten nach Umlaufzeit und Radius sowie eine Himmelskarte, Kandidaten mit erdähnlichem Radius und Temperatur.
- **Asteroiden:** Vorbeiflüge pro Tag, Abstand und Durchmesser, potenziell gefährliche Annäherungen, Bahnklassen aus den ersten fünf Katalogseiten.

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
              dbt staging (Views)
                     │
                     ▼
              dbt marts (Tabellen)
                     │
                     ▼
                 Streamlit
```

| Schritt | Dateien |
| --- | --- |
| Extract | `src/extract_exoplanets.py`, `src/extract_asteroids.py` |
| Load | `src/load_exoplanets.py`, `src/load_asteroids.py` |
| Transform | `dbt/models/staging/`, `dbt/models/marts/` |
| App | `app.py` |

**Exoplaneten.** Ein Request holt den aktuellen Katalog. Der Load schreibt eine Bronze-Zeile pro Planet.

**Asteroiden.** Der Feed liefert Vorbeiflüge vom 5. November 2026 bis 31. Dezember 2027, in Fenstern von höchstens sieben Tagen. Lokal merkt sich `feed_state.json` den nächsten Start, danach läuft der Extract inkrementell. Browse holt fünf Katalogseiten und zeigt Pagination. Die Bahnklassen stammen aus diesem Katalogausschnitt, nicht aus den Vorbeiflügen.

Staging bereinigt die JSON-Felder. Die Marts sind die Tabellen, die die App abfragt. `dbt test` prüft unter anderem eindeutige Planetennamen und wichtige Felder.

Rohdaten kommen nicht ins Repo. Von den Daten liegt nur die Warehouse-Datei im Repo, damit die App ohne Extract und ohne API-Key gestartet werden kann.

## GitHub Actions

- **CI** bei Push und Pull Request: installiert die Abhängigkeiten und kompiliert die Python-Dateien.
- **Pipeline** manuell oder montags um 06:00 UTC: Extract, Load, `dbt run`, `dbt test`. Der Key kommt aus dem Repository-Secret `NASA_API_KEY`. Die neue Datenbank wird als Artifact `space-duckdb` hochgeladen. Die Datei im Repo bleibt der zuletzt committete Stand.

## Datenquellen

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/), Tabelle `pscomppars`
- [NASA NeoWs](https://api.nasa.gov/), Feed und Browse
