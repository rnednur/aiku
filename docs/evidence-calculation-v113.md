# v0.113 — Change assessment, counterfactuals and causal uncertainty

Definition 0.86.0; 40 newly implemented required routes. Temporal: **240/320 (75.0%)**, 60/80 hypotheses; overall **3,255/3,671 (88.7%)**, 810/914 complete hypotheses and 2380 distinct calculator IDs.

New mechanisms:

- `time.int.change-regression`
- `time.int.change-improvement`
- `time.int.spillover-regression`
- `time.int.rollback-validation-gap`
- `time.int.control-contamination`
- `time.int.concurrent-change-confounding`
- `time.int.causal-lag-gap`
- `time.int.dependency-lag-gap`
- `time.int.regression-to-mean`
- `time.int.baseline-contamination`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`, `change`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 113 --expand positive --output /tmp/aiku-temporal-113-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition.json --snapshot /tmp/aiku-temporal-113-dl-snapshot.json --overlay examples/evidence-calculation-v113/overlay.json --request examples/evidence-calculation-v113/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 113 --expand positive-ul --output /tmp/aiku-temporal-113-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition.json --snapshot /tmp/aiku-temporal-113-ul-snapshot.json --overlay examples/evidence-calculation-v113/overlay.json --request examples/evidence-calculation-v113/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition-silent.json --snapshot examples/evidence-calculation-v113/positive-silent.json --overlay examples/evidence-calculation-v113/overlay-silent.json --request examples/evidence-calculation-v113/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition-cohort.json --snapshot examples/evidence-calculation-v113/positive-cohort.json --overlay examples/evidence-calculation-v113/overlay-cohort.json --request examples/evidence-calculation-v113/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition-flapping.json --snapshot examples/evidence-calculation-v113/positive-flapping.json --overlay examples/evidence-calculation-v113/overlay-flapping.json --request examples/evidence-calculation-v113/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v113/definition-change.json --snapshot examples/evidence-calculation-v113/positive-change.json --overlay examples/evidence-calculation-v113/overlay-change.json --request examples/evidence-calculation-v113/request-dl-change.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-change-regression-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
