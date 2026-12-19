SELECT
    discovery_facility,
    count(*) as planet_count,
    min(discovery_year) as first_year,
    max(discovery_year) as last_year
from {{ ref('stg_exoplanets') }}
where discovery_facility is not null
group by discovery_facility