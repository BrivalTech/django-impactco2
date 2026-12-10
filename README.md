# django-impactco2

Client Python/Django pour l'API Impact CO2 (ADEME), avec des composants 
d'affichage accessibles.

Paquet open source non officiel, utilisant l'API Impact CO2 (ADEME)

## Statut
Projet en cours de développement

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


## Licence

[MIT](https://github.com/brivaltech/django-impactco2/blob/main/LICENSE)
