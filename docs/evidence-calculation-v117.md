# v0.117 — Energy intensity, equipment efficiency and auxiliary consumption

Definition 0.90.0; 40 newly implemented required routes. Site Energy & Investment: **80/192 (41.7%)**, 20/48 hypotheses; overall **3,415/3,671 (93.0%)**, 850/914 complete hypotheses and 2507 distinct calculator IDs.

New mechanisms:

- `site.en.energy-per-gb`
- `site.en.energy-per-active-user`
- `site.en.idle-baseload`
- `site.en.cooling-overhead`
- `site.en.rectifier-loss`
- `site.en.battery-charging-load`
- `site.en.hardware-efficiency-gap`
- `site.en.load-energy-slope`
- `site.en.rf-efficiency-loss`
- `site.en.downlink-uplink-mix`

These are typed, read-only evidence recipes over independently qualified synthetic observations, exact scope and normalized meter, resource, delivery and scenario accounting. The comparison contracts use DL/UL as service-context scope, not an assignment or sum of site-wide energy by radio direction. The historical contracts intentionally have no direction field, preserving exact site or cluster meter boundaries and baseline windows. W × seconds / 3,600,000 gives kWh; decimal GB and window-distinct approved aggregate active-user counts are separate denominators. Upstream normalization, meter calibration, weather and coverage context, protected-service eligibility, comparator quality and scenario qualification are externally verified inputs, not supplied field measurements. Any residual is unattributed unless independently verified; missing, suppressed, censored or conflicting data never becomes zero. Thresholds and abstract score scenarios are invented illustrative criteria, not an actual tariff, ROI, investment ranking or operator policy. No energy-state activation, site control, coverage removal, investment decision or causal benefit claim is authorized. NR represents dual-compatible hypotheses; no real LTE/NR vendor mappings or production validation are claimed.

Exact historical definition pins (four routes each, separate directionless replays): `meter-boundary-gap`, `energy-per-gb`, `energy-per-active-user`, `idle-baseload`, `cooling-overhead`.

## Replay

```bash
python scripts/build_site_energy_calculation.py --release 117 --expand positive --output /tmp/aiku-site-117-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition.json --snapshot /tmp/aiku-site-117-dl-snapshot.json --overlay examples/evidence-calculation-v117/overlay.json --request examples/evidence-calculation-v117/request-dl.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-investment-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_site_energy_calculation.py --release 117 --expand positive-ul --output /tmp/aiku-site-117-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition.json --snapshot /tmp/aiku-site-117-ul-snapshot.json --overlay examples/evidence-calculation-v117/overlay.json --request examples/evidence-calculation-v117/request-ul.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-investment-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition-meter-boundary-gap.json --snapshot examples/evidence-calculation-v117/positive-meter-boundary-gap.json --overlay examples/evidence-calculation-v117/overlay-meter-boundary-gap.json --request examples/evidence-calculation-v117/request-meter-boundary-gap.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-meter-boundary-gap-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition-energy-per-gb.json --snapshot examples/evidence-calculation-v117/positive-energy-per-gb.json --overlay examples/evidence-calculation-v117/overlay-energy-per-gb.json --request examples/evidence-calculation-v117/request-energy-per-gb.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-energy-per-gb-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition-energy-per-active-user.json --snapshot examples/evidence-calculation-v117/positive-energy-per-active-user.json --overlay examples/evidence-calculation-v117/overlay-energy-per-active-user.json --request examples/evidence-calculation-v117/request-energy-per-active-user.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-energy-per-active-user-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition-idle-baseload.json --snapshot examples/evidence-calculation-v117/positive-idle-baseload.json --overlay examples/evidence-calculation-v117/overlay-idle-baseload.json --request examples/evidence-calculation-v117/request-idle-baseload.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-idle-baseload-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v117/definition-cooling-overhead.json --snapshot examples/evidence-calculation-v117/positive-cooling-overhead.json --overlay examples/evidence-calculation-v117/overlay-cooling-overhead.json --request examples/evidence-calculation-v117/request-cooling-overhead.json --pack knowledge/packs/site-energy-investment --bindings examples/evidence-bindings/site-energy-cooling-overhead-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
```
