SELECT
    size_class,
    count(*) as planet_count
from {{ ref('fct_planets') }}
group by size_class
