# v0.116 — Meter boundary, energy accounting and exposure denominators

Definition 0.89.0; 40 newly implemented required routes. Site Energy & Investment: **40/192 (20.8%)**, 10/48 hypotheses; overall **3,375/3,671 (91.9%)**, 840/914 complete hypotheses and 2473 distinct calculator IDs.

New mechanisms:

- `site.en.meter-boundary-gap`
- `site.en.meter-overlap`
- `site.en.energy-unit-gap`
- `site.en.energy-counter-gap`
- `site.en.energy-window-gap`
- `site.en.traffic-denominator-gap`
- `site.en.active-user-denominator`
- `site.en.shared-site-allocation`
- `site.en.unmetered-auxiliary`
- `site.en.power-source-switch`

These are typed, read-only evidence recipes over independently qualified synthetic observations, exact scope and normalized meter, resource, delivery and scenario accounting. The comparison contracts use DL/UL as service-context scope, not an assignment or sum of site-wide energy by radio direction. The historical contracts intentionally have no direction field, preserving exact site or cluster meter boundaries and baseline windows. W × seconds / 3,600,000 gives kWh; decimal GB and window-distinct approved aggregate active-user counts are separate denominators. Upstream normalization, meter calibration, weather and coverage context, protected-service eligibility, comparator quality and scenario qualification are externally verified inputs, not supplied field measurements. Any residual is unattributed unless independently verified; missing, suppressed, censored or conflicting data never becomes zero. Thresholds and abstract score scenarios are invented illustrative criteria, not an actual tariff, ROI, investment ranking or operator policy. No energy-state activation, site control, coverage removal, investment decision or causal benefit claim is authorized. NR represents dual-compatible hypotheses; no real LTE/NR vendor mappings or production validation are claimed.

Exact historical definition pins (four routes each, separate directionless replays): `meter-boundary-gap`.

## Replay

```bash
python scripts/build_site_energy_calculation.py --release 116 --expand positive --output /tmp/aiku-site-116-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v116/definition.json --snapshot /tmp/aiku-site-116-dl-snapshot.json --overlay examples/evidence-calculation-v116/overlay.json --request examples/evidence-calculation-v116/request-dl.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-investment-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_site_energy_calculation.py --release 116 --expand positive-ul --output /tmp/aiku-site-116-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v116/definition.json --snapshot /tmp/aiku-site-116-ul-snapshot.json --overlay examples/evidence-calculation-v116/overlay.json --request examples/evidence-calculation-v116/request-ul.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-investment-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v116/definition-meter-boundary-gap.json --snapshot examples/evidence-calculation-v116/positive-meter-boundary-gap.json --overlay examples/evidence-calculation-v116/overlay-meter-boundary-gap.json --request examples/evidence-calculation-v116/request-meter-boundary-gap.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-meter-boundary-gap-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
```
