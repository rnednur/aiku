# v0.108 — Temporal data quality, alignment and measurement integrity

Definition 0.81.0; 40 newly implemented required routes. Temporal: **40/320 (12.5%)**, 10/80 hypotheses; overall **3,055/3,671 (83.2%)**, 760/914 complete hypotheses and 2228 distinct calculator IDs.

New mechanisms:

- `time.int.event-time-gap`
- `time.int.clock-jump-gap`
- `time.int.late-window-gap`
- `time.int.missing-telemetry-gap`
- `time.int.counter-reset-gap`
- `time.int.metric-revision-gap`
- `time.int.timezone-calendar-gap`
- `time.int.aggregation-window-gap`
- `time.int.ratio-aggregation-gap`
- `time.int.exposure-time-denominator`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 108 --expand positive --output /tmp/aiku-temporal-108-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v108/definition.json --snapshot /tmp/aiku-temporal-108-dl-snapshot.json --overlay examples/evidence-calculation-v108/overlay.json --request examples/evidence-calculation-v108/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 108 --expand positive-ul --output /tmp/aiku-temporal-108-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v108/definition.json --snapshot /tmp/aiku-temporal-108-ul-snapshot.json --overlay examples/evidence-calculation-v108/overlay.json --request examples/evidence-calculation-v108/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
```
