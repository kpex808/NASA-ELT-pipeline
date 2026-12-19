SELECT
    source_file,
    asteroid->>'id' as asteroid_id,
    asteroid->>'name' as asteroid_name,
    try_cast(approach->>'close_approach_date' as date) as approach_date,
    try_cast(approach->>'miss_distance'->>'kilometers' as double) as miss_distance_km,
    try_cast(approach->>'miss_distance'->>'lunar' as double) as miss_distance_lunar,
    try_cast(approach->>'relative_velocity'->>'kilometers_per_second' as double) as velocity_km_s,
    try_cast(asteroid->'estimated_diameter'->'meters'->>'estimated_diameter_min' as double) as diameter_min_m,
    try_cast(asteroid->'estimated_diameter'->'meters'->>'estimated_diameter_max' as double) as diameter_max_m,
    try_cast(asteroid->>'absolute_magnitude_h' as double) as absolute_magnitude_h,
    try_cast(asteroid->>'is_potentially_hazardous_asteroid' as boolean) as is_potentially_hazardous,
    try_cast(asteroid->>'is_sentry_object' as boolean) as is_sentry_object
from {{ source('bronze', 'asteroids_feed_raw') }},
json_each(payload->'near_earth_objects') as days(approach_date, asteroids),
unnest(cast(asteroids as json[])) as u(asteroid),
unnest(cast(asteroid->'close_approach_data' as json[])) as a(approach)