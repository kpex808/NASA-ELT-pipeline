SELECT
    planet_name,
    host_star,
    discovery_method,
    discovery_year,
    discovery_facility,
    radius_earth,
    mass_earth,
    orbital_period_days,
    equilibrium_temperature_k,
    star_spectral_type,
    distance_parsec,
    right_ascension,
    declination,
    is_controversial,
    case
        when radius_earth < 1.25 then 'Earth-sized'
        when radius_earth < 2 then 'Super-Earth'
        when radius_earth < 6 then 'Neptune-sized'
        else 'Jupiter-sized'
    end as size_class
from {{ ref('stg_exoplanets') }}
where radius_earth is not null