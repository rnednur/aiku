# v0.115 — Business context, priority sensitivity and outcome feedback (temporal route inventory complete)

Definition 0.88.0; 40 newly implemented required routes. Temporal: **320/320 (100.0%)**, 80/80 hypotheses; overall **3,335/3,671 (90.8%)**, 830/914 complete hypotheses and 2441 distinct calculator IDs.

New mechanisms:

- `time.int.priority-uncertainty-gap`
- `time.int.benefit-risk-gap`
- `time.int.business-criticality-gap`
- `time.int.contract-context-gap`
- `time.int.cost-estimate-context-gap`
- `time.int.post-change-benefit-gap`
- `time.int.risk-signal-v-outcome`
- `time.int.decision-feedback-gap`
- `time.int.sla-window-gap`
- `time.int.scheduled-maintenance-gap`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`, `change`, `forecast`, `priority`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 115 --expand positive --output /tmp/aiku-temporal-115-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition.json --snapshot /tmp/aiku-temporal-115-dl-snapshot.json --overlay examples/evidence-calculation-v115/overlay.json --request examples/evidence-calculation-v115/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 115 --expand positive-ul --output /tmp/aiku-temporal-115-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition.json --snapshot /tmp/aiku-temporal-115-ul-snapshot.json --overlay examples/evidence-calculation-v115/overlay.json --request examples/evidence-calculation-v115/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-silent.json --snapshot examples/evidence-calculation-v115/positive-silent.json --overlay examples/evidence-calculation-v115/overlay-silent.json --request examples/evidence-calculation-v115/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-cohort.json --snapshot examples/evidence-calculation-v115/positive-cohort.json --overlay examples/evidence-calculation-v115/overlay-cohort.json --request examples/evidence-calculation-v115/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-flapping.json --snapshot examples/evidence-calculation-v115/positive-flapping.json --overlay examples/evidence-calculation-v115/overlay-flapping.json --request examples/evidence-calculation-v115/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-change.json --snapshot examples/evidence-calculation-v115/positive-change.json --overlay examples/evidence-calculation-v115/overlay-change.json --request examples/evidence-calculation-v115/request-dl-change.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-change-regression-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-forecast.json --snapshot examples/evidence-calculation-v115/positive-forecast.json --overlay examples/evidence-calculation-v115/overlay-forecast.json --request examples/evidence-calculation-v115/request-dl-forecast.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-service-forecast-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v115/definition-priority.json --snapshot examples/evidence-calculation-v115/positive-priority.json --overlay examples/evidence-calculation-v115/overlay-priority.json --request examples/evidence-calculation-v115/request-dl-priority.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-priority-uncertainty-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
