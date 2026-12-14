# django-impactco2

Python/Django client for the Impact CO2 API (ADEME), featuring accessible display components.

This is an unofficial open-source package, using the Impact CO2 API (ADEME).

## Status

Project currently under development

## Usage

```python
from impactco2.client import ImpactCO2Client
from impactco2.models import TransportQuery

with ImpactCO2Client(api_key="your-api-key") as client:
    result = client.transport(TransportQuery(distance_km=120, occupancy=2))

for emission in result.emissions:
    print(emission.label, emission.kg_co2e_per_person)
```

Emission values are in kg CO₂e **per person**. An API key is optional but
recommended: request one from the Impact CO2 team (ADEME).

Data source: Impact CO2 (ADEME).

## Caching

Results are cached in memory for 24 hours: the same query does not call the API
again until its cached result expires.

When the API is unavailable and an expired result is cached, the client returns
it instead of raising an error. The result then has `from_cache=True` and
`is_stale=True`, so you can tell your users the data may be out of date.
`fetched_at` always gives the date the data was actually retrieved from the API.

To change the cache duration, pass your own cache:

```python
from impactco2.cache import InMemoryCache

client = ImpactCO2Client(cache=InMemoryCache(ttl_seconds=6 * 60 * 60))
```

The cache lives in the current process and is lost when it restarts.

## License

[MIT](LICENSE)
