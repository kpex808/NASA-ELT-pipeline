SELECT
    discovery_year,
    discovery_method,
    count(*) as planet_count
from {{ ref('stg_exoplanets') }}
where discovery_year is not null
group by discovery_year, discovery_method