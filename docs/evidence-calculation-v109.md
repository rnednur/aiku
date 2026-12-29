# v0.109 — Chronic and silent service degradation

Definition 0.82.0; 40 newly implemented required routes. Temporal: **80/320 (25.0%)**, 20/80 hypotheses; overall **3,095/3,671 (84.3%)**, 770/914 complete hypotheses and 2258 distinct calculator IDs.

New mechanisms:

- `time.int.silent-service-degradation`
- `time.int.chronic-cohort-degradation`
- `time.int.chronic-access-degradation`
- `time.int.chronic-throughput-degradation`
- `time.int.chronic-latency-degradation`
- `time.int.chronic-mobility-degradation`
- `time.int.chronic-retainability-degradation`
- `time.int.gradual-degradation`
- `time.int.persistent-service-step`
- `time.int.tail-experience-degradation`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 109 --expand positive --output /tmp/aiku-temporal-109-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v109/definition.json --snapshot /tmp/aiku-temporal-109-dl-snapshot.json --overlay examples/evidence-calculation-v109/overlay.json --request examples/evidence-calculation-v109/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 109 --expand positive-ul --output /tmp/aiku-temporal-109-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v109/definition.json --snapshot /tmp/aiku-temporal-109-ul-snapshot.json --overlay examples/evidence-calculation-v109/overlay.json --request examples/evidence-calculation-v109/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v109/definition-silent.json --snapshot examples/evidence-calculation-v109/positive-silent.json --overlay examples/evidence-calculation-v109/overlay-silent.json --request examples/evidence-calculation-v109/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v109/definition-cohort.json --snapshot examples/evidence-calculation-v109/positive-cohort.json --overlay examples/evidence-calculation-v109/overlay-cohort.json --request examples/evidence-calculation-v109/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
