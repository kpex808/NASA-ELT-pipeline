select
    orbit_class,
    count(*) as asteroid_count
from {{ ref('stg_asteroids_browse') }}
group by orbit_class
