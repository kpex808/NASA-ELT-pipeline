select
    asteroid_id,
    asteroid_name,
    approach_date,
    miss_distance_km,
    miss_distance_lunar,
    velocity_km_s,
    diameter_min_m,
    diameter_max_m,
    (diameter_min_m + diameter_max_m) / 2 as diameter_m,
    absolute_magnitude_h,
    is_potentially_hazardous,
    is_sentry_object
from {{ ref('stg_asteroids_feed') }}
