from pathlib import Path

import altair as alt
import duckdb
import streamlit as st

DB_PATH = Path(__file__).resolve().parent / "data" / "warehouse" / "space" / "space.duckdb"

st.set_page_config(page_title="Planeten und Asteroiden", layout="wide")
section = st.radio(
    "Bereich",
    ["Exoplaneten", "Asteroiden"],
    horizontal=True,
    label_visibility="collapsed",
)


@st.cache_resource
def connect():
    return duckdb.connect(str(DB_PATH), read_only=True)


def query(sql):
    return connect().execute(sql).df()


if section == "Exoplaneten":
    st.title("Bestätigte Exoplaneten")
    st.caption("Quelle: NASA Exoplanet Archive. Radien und Massen sind in Erd-Einheiten.")

    discoveries, sizes, facilities, planets, candidates = st.tabs(
        ["Entdeckungen", "Größenklassen", "Observatorien", "Planeten", "Kandidaten"]
    )

    with discoveries:
        frame = query(
            """
            select discovery_year, discovery_method, planet_count
            from main_marts.mart_discoveries_by_year
            order by discovery_year
            """
        )
        chart = (
            alt.Chart(frame)
            .mark_area()
            .encode(
                x=alt.X("discovery_year:O", title="Jahr"),
                y=alt.Y("planet_count:Q", stack="zero", title="Planeten"),
                color=alt.Color("discovery_method:N", title="Methode"),
                tooltip=[
                    alt.Tooltip("discovery_year:O", title="Jahr"),
                    alt.Tooltip("discovery_method:N", title="Methode"),
                    alt.Tooltip("planet_count:Q", title="Planeten"),
                ],
            )
        )
        st.altair_chart(chart, use_container_width=True)

    with sizes:
        frame = query(
            """
            select size_class, planet_count
            from main_marts.mart_size_classes
            """
        )
        order = ["Earth-sized", "Super-Earth", "Neptune-sized", "Jupiter-sized"]
        chart = (
            alt.Chart(frame)
            .mark_bar()
            .encode(
                y=alt.Y("size_class:N", sort=order, title="Größenklasse"),
                x=alt.X("planet_count:Q", title="Planeten"),
                tooltip=[
                    alt.Tooltip("size_class:N", title="Größenklasse"),
                    alt.Tooltip("planet_count:Q", title="Planeten"),
                ],
            )
        )
        st.altair_chart(chart, use_container_width=True)

    with facilities:
        frame = query(
            """
            select discovery_facility, planet_count, first_year, last_year
            from main_marts.mart_facilities
            order by planet_count desc
            limit 15
            """
        )
        chart = (
            alt.Chart(frame)
            .mark_bar()
            .encode(
                y=alt.Y("discovery_facility:N", sort="-x", title="Observatorium"),
                x=alt.X("planet_count:Q", title="Planeten"),
                tooltip=[
                    alt.Tooltip("discovery_facility:N", title="Observatorium"),
                    alt.Tooltip("planet_count:Q", title="Planeten"),
                    alt.Tooltip("first_year:Q", title="Erstes Jahr", format="d"),
                    alt.Tooltip("last_year:Q", title="Letztes Jahr", format="d"),
                ],
            )
        )
        st.altair_chart(chart, use_container_width=True)

    with planets:
        frame = query(
            """
            select
                planet_name,
                discovery_method,
                discovery_year,
                radius_earth,
                orbital_period_days,
                right_ascension,
                declination
            from main_marts.fct_planets
            where orbital_period_days > 0
            """
        )
        methods = st.multiselect(
            "Entdeckungsmethode",
            sorted(frame["discovery_method"].dropna().unique()),
            placeholder="Alle Methoden",
        )
        shown = frame[frame["discovery_method"].isin(methods)] if methods else frame
        scatter = (
            alt.Chart(shown)
            .mark_circle(opacity=0.7)
            .encode(
                x=alt.X("orbital_period_days:Q", scale=alt.Scale(type="log"), title="Umlaufzeit in Tagen"),
                y=alt.Y("radius_earth:Q", scale=alt.Scale(type="log"), title="Radius in Erdradien"),
                color=alt.Color("discovery_method:N", title="Methode"),
                tooltip=[
                    alt.Tooltip("planet_name:N", title="Planet"),
                    alt.Tooltip("discovery_method:N", title="Methode"),
                    alt.Tooltip("discovery_year:Q", title="Jahr", format="d"),
                    alt.Tooltip("radius_earth:Q", title="Radius in Erdradien", format=".2f"),
                    alt.Tooltip("orbital_period_days:Q", title="Umlaufzeit in Tagen", format=".1f"),
                ],
            )
        )
        st.altair_chart(scatter, use_container_width=True)
        sky = (
            alt.Chart(shown)
            .mark_circle(opacity=0.6)
            .encode(
                x=alt.X("right_ascension:Q", scale=alt.Scale(reverse=True), title="Rektaszension"),
                y=alt.Y("declination:Q", title="Deklination"),
                color=alt.Color("discovery_method:N", legend=None),
                tooltip=[
                    alt.Tooltip("planet_name:N", title="Planet"),
                    alt.Tooltip("right_ascension:Q", title="Rektaszension", format=".2f"),
                    alt.Tooltip("declination:Q", title="Deklination", format=".2f"),
                ],
            )
        )
        st.altair_chart(sky, use_container_width=True)

    with candidates:
        st.caption("Kandidaten mit gemessenem Radius und Gleichgewichtstemperatur. Keine Aussage über Bewohnbarkeit.")
        frame = query(
            """
            select
                planet_name,
                host_star,
                radius_earth,
                equilibrium_temperature_c,
                orbital_period_days,
                distance_parsec,
                discovery_year
            from main_marts.mart_candidate_planets
            order by equilibrium_temperature_c
            """
        )
        st.dataframe(
            frame,
            column_config={
                "planet_name": "Planet",
                "host_star": "Stern",
                "radius_earth": st.column_config.NumberColumn("Radius in Erdradien", format="%.2f"),
                "equilibrium_temperature_c": st.column_config.NumberColumn("Temperatur °C", format="%.1f"),
                "orbital_period_days": st.column_config.NumberColumn("Umlaufzeit in Tagen", format="%.1f"),
                "distance_parsec": st.column_config.NumberColumn("Entfernung in Parsec", format="%.1f"),
                "discovery_year": st.column_config.NumberColumn("Entdeckungsjahr", format="%d"),
            },
            hide_index=True,
            use_container_width=True,
        )
else:
    st.title("Nahe Asteroiden")
    st.caption("Quelle: NASA NeoWs. Vorbeiflüge vom 5. November 2026 bis 31. Dezember 2027.")

    by_day, approaches, hazardous, orbits = st.tabs(
        ["Pro Tag", "Vorbeiflüge", "Gefährlich", "Bahnklassen"]
    )

    with by_day:
        frame = query(
            """
            select approach_date, approach_count, hazardous_count
            from main_marts.mart_approaches_by_day
            order by approach_date
            """
        )
        long = frame.melt(
            id_vars="approach_date",
            value_vars=["approach_count", "hazardous_count"],
            var_name="series",
            value_name="count",
        )
        long["series"] = long["series"].map(
            {"approach_count": "Alle", "hazardous_count": "Gefährlich"}
        )
        chart = (
            alt.Chart(long)
            .mark_line(point=True)
            .encode(
                x=alt.X("approach_date:T", title="Datum"),
                y=alt.Y("count:Q", title="Vorbeiflüge"),
                color=alt.Color(
                    "series:N",
                    title="Art",
                    scale=alt.Scale(domain=["Alle", "Gefährlich"], range=["#4c78a8", "#e45756"]),
                ),
                tooltip=[
                    alt.Tooltip("approach_date:T", title="Datum"),
                    alt.Tooltip("series:N", title="Art"),
                    alt.Tooltip("count:Q", title="Vorbeiflüge"),
                ],
            )
        )
        st.altair_chart(chart, use_container_width=True)

    with approaches:
        frame = query(
            """
            select
                asteroid_name,
                approach_date,
                miss_distance_lunar,
                velocity_km_s,
                diameter_m,
                is_potentially_hazardous
            from main_marts.fct_close_approaches
            """
        )
        frame["hazard"] = frame["is_potentially_hazardous"].map(
            {True: "Gefährlich", False: "Übrige"}
        )
        scatter = (
            alt.Chart(frame)
            .mark_circle(opacity=0.75)
            .encode(
                x=alt.X(
                    "miss_distance_lunar:Q",
                    scale=alt.Scale(type="log"),
                    title="Abstand in Mondentfernungen",
                ),
                y=alt.Y("diameter_m:Q", scale=alt.Scale(type="log"), title="Durchmesser in Metern"),
                color=alt.Color(
                    "hazard:N",
                    title="Einstufung",
                    scale=alt.Scale(domain=["Übrige", "Gefährlich"], range=["#4c78a8", "#e45756"]),
                ),
                tooltip=[
                    alt.Tooltip("asteroid_name:N", title="Asteroid"),
                    alt.Tooltip("approach_date:T", title="Datum"),
                    alt.Tooltip("miss_distance_lunar:Q", title="Abstand in Mondentfernungen", format=".1f"),
                    alt.Tooltip("diameter_m:Q", title="Durchmesser in Metern", format=".0f"),
                    alt.Tooltip("velocity_km_s:Q", title="Geschwindigkeit in km/s", format=".1f"),
                    alt.Tooltip("hazard:N", title="Einstufung"),
                ],
            )
        )
        st.altair_chart(scatter, use_container_width=True)

    with hazardous:
        st.caption("Als potenziell gefährlich eingestuft. Keine Aussage über einen Einschlag.")
        frame = query(
            """
            select
                asteroid_name,
                approach_date,
                miss_distance_km,
                miss_distance_lunar,
                velocity_km_s,
                diameter_m,
                is_sentry_object
            from main_marts.mart_hazardous_approaches
            order by miss_distance_km
            """
        )
        st.dataframe(
            frame,
            column_config={
                "asteroid_name": "Asteroid",
                "approach_date": st.column_config.DateColumn("Datum"),
                "miss_distance_km": st.column_config.NumberColumn("Abstand in km", format="%.0f"),
                "miss_distance_lunar": st.column_config.NumberColumn("Mondentfernungen", format="%.1f"),
                "velocity_km_s": st.column_config.NumberColumn("Geschwindigkeit in km/s", format="%.1f"),
                "diameter_m": st.column_config.NumberColumn("Durchmesser in Metern", format="%.0f"),
                "is_sentry_object": st.column_config.CheckboxColumn("Sentry"),
            },
            hide_index=True,
            use_container_width=True,
        )

    with orbits:
        st.caption("Erste fünf Katalogseiten, 100 von 63.419 bekannten erdnahen Asteroiden.")
        frame = query(
            """
            select orbit_class, asteroid_count
            from main_marts.mart_orbit_classes
            """
        )
        labels = {"ATE": "Aten", "APO": "Apollo", "AMO": "Amor"}
        frame["orbit_class_label"] = frame["orbit_class"].map(labels).fillna(frame["orbit_class"])
        order = ["Aten", "Apollo", "Amor"]
        chart = (
            alt.Chart(frame)
            .mark_bar()
            .encode(
                y=alt.Y("orbit_class_label:N", sort=order, title="Bahnklasse"),
                x=alt.X("asteroid_count:Q", title="Asteroiden"),
                tooltip=[
                    alt.Tooltip("orbit_class_label:N", title="Bahnklasse"),
                    alt.Tooltip("asteroid_count:Q", title="Asteroiden"),
                ],
            )
        )
        st.altair_chart(chart, use_container_width=True)
