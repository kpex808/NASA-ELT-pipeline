select
    asteroid_id,
    asteroid_name,
    approach_date,
    miss_distance_km,
    miss_distance_lunar,
    velocity_km_s,
    diameter_m,
    is_sentry_object
from {{ ref('fct_close_approaches') }}
where is_potentially_hazardous
order by miss_distance_km
