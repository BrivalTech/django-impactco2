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

## Django template tags

Add the app to your settings:

```python
INSTALLED_APPS = [
    # ...
    "impactco2",
]
```

Then display a result in a template:

```django
{% load impactco2 %}

{% impactco2_table result %}
{% impactco2_chart result %}
{% impactco2_source result %}
```

- `impactco2_table`: an accessible table, sorted from the lowest to the highest emissions.
- `impactco2_chart`: a horizontal bar chart in SVG, with a one-sentence summary.
- `impactco2_source`: the data source, the retrieval date and a warning when the data may be out of date.

The components are designed for accessibility (RGAA / WCAG) and low impact:
no JavaScript, no external resources, no imposed styles. Style them with the
`impactco2-table`, `impactco2-chart`, `impactco2-source` and `impactco2-stale`
CSS classes. The chart uses `currentColor`, so it follows your text colour.

Texts are available in English and French, and follow the active Django
language. Dates are shown in your site's `TIME_ZONE`.
## License

[MIT](LICENSE)
