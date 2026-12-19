SELECT
    planet_name,
    host_star,
    radius_earth,
    round(equilibrium_temperature_k - 273.15, 1) as equilibrium_temperature_c,
    orbital_period_days,
    distance_parsec,
    discovery_year
from {{ ref('stg_exoplanets') }}
where radius_earth between 0.8 and 1.5
    and equilibrium_temperature_k between 250 and 350
    and is_controversial = 0