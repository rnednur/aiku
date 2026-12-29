# v0.114 — Forecasts, warning validation and time-held-out testing

Definition 0.87.0; 40 newly implemented required routes. Temporal: **280/320 (87.5%)**, 70/80 hypotheses; overall **3,295/3,671 (89.8%)**, 820/914 complete hypotheses and 2411 distinct calculator IDs.

New mechanisms:

- `time.int.service-risk-forecast`
- `time.int.capacity-breach-forecast`
- `time.int.forecast-calibration-gap`
- `time.int.forecast-baseline-skill-gap`
- `time.int.forecast-drift`
- `time.int.forecast-horizon-gap`
- `time.int.forecast-leakage`
- `time.int.early-warning-false-negative`
- `time.int.early-warning-false-positive`
- `time.int.warning-outcome-censoring`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`, `change`, `forecast`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 114 --expand positive --output /tmp/aiku-temporal-114-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition.json --snapshot /tmp/aiku-temporal-114-dl-snapshot.json --overlay examples/evidence-calculation-v114/overlay.json --request examples/evidence-calculation-v114/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 114 --expand positive-ul --output /tmp/aiku-temporal-114-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition.json --snapshot /tmp/aiku-temporal-114-ul-snapshot.json --overlay examples/evidence-calculation-v114/overlay.json --request examples/evidence-calculation-v114/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition-silent.json --snapshot examples/evidence-calculation-v114/positive-silent.json --overlay examples/evidence-calculation-v114/overlay-silent.json --request examples/evidence-calculation-v114/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition-cohort.json --snapshot examples/evidence-calculation-v114/positive-cohort.json --overlay examples/evidence-calculation-v114/overlay-cohort.json --request examples/evidence-calculation-v114/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition-flapping.json --snapshot examples/evidence-calculation-v114/positive-flapping.json --overlay examples/evidence-calculation-v114/overlay-flapping.json --request examples/evidence-calculation-v114/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition-change.json --snapshot examples/evidence-calculation-v114/positive-change.json --overlay examples/evidence-calculation-v114/overlay-change.json --request examples/evidence-calculation-v114/request-dl-change.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-change-regression-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v114/definition-forecast.json --snapshot examples/evidence-calculation-v114/positive-forecast.json --overlay examples/evidence-calculation-v114/overlay-forecast.json --request examples/evidence-calculation-v114/request-dl-forecast.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-service-forecast-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
