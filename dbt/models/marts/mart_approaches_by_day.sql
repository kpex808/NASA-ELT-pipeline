select
    approach_date,
    count(*) as approach_count,
    count(*) filter (where is_potentially_hazardous) as hazardous_count
from {{ ref('fct_close_approaches') }}
group by approach_date
