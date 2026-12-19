select
    source_file,
    try_cast(payload->'page'->>'number' as integer) as page_number,
    asteroid->>'id' as asteroid_id,
    asteroid->>'name' as asteroid_name,
    asteroid->>'designation' as designation,
    try_cast(asteroid->'estimated_diameter'->'meters'->>'estimated_diameter_min' as double) as diameter_min_m,
    try_cast(asteroid->'estimated_diameter'->'meters'->>'estimated_diameter_max' as double) as diameter_max_m,
    try_cast(asteroid->>'absolute_magnitude_h' as double) as absolute_magnitude_h,
    try_cast(asteroid->>'is_potentially_hazardous_asteroid' as boolean) as is_potentially_hazardous,
    try_cast(asteroid->>'is_sentry_object' as boolean) as is_sentry_object,
    asteroid->'orbital_data'->'orbit_class'->>'orbit_class_type' as orbit_class,
    try_cast(asteroid->'orbital_data'->>'orbital_period' as double) as orbital_period_days,
    try_cast(asteroid->'orbital_data'->>'minimum_orbit_intersection' as double) as minimum_orbit_intersection_au
from {{ source('bronze', 'asteroids_browse_raw') }},
unnest(cast(payload->'near_earth_objects' as json[])) as u(asteroid)