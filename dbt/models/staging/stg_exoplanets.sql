{{ config(materialized='table') }}

SELECT
    extracted_at,
    planet->>'pl_name' as planet_name,
    planet->>'hostname' as host_star,
    try_cast(planet->>'sy_snum' as integer) as star_count,
    try_cast(planet->>'sy_pnum' as integer) as planet_count,
    planet->>'discoverymethod' as discovery_method,
    try_cast(planet->>'disc_year' as integer) as discovery_year,
    planet->>'disc_facility' as discovery_facility,
    try_cast(planet->>'pl_rade' as double) as radius_earth,
    try_cast(planet->>'pl_bmasse' as double) as mass_earth,
    planet->>'pl_bmassprov' as mass_type,
    try_cast(planet->>'pl_orbper' as double) as orbital_period_days,
    try_cast(planet->>'pl_eqt' as double) as equilibrium_temperature_k,
    planet->>'st_spectype' as star_spectral_type,
    try_cast(planet->>'st_teff' as double) as star_temperature_k,
    try_cast(planet->>'st_rad' as double) as star_radius_sun,
    try_cast(planet->>'sy_dist' as double) as distance_parsec,
    try_cast(planet->>'ra' as double) as right_ascension,
    try_cast(planet->>'dec' as double) as declination,
    try_cast(planet->>'pl_controv_flag' as integer) as is_controversial
FROM {{ source('bronze', 'exoplanets_raw') }},
unnest(cast(payload as json[])) as u(planet)