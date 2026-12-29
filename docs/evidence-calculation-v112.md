# v0.112 — Cohort exposure and customer experience

Definition 0.85.0; 40 newly implemented required routes. Temporal: **200/320 (62.5%)**, 50/80 hypotheses; overall **3,215/3,671 (87.6%)**, 800/914 complete hypotheses and 2350 distinct calculator IDs.

New mechanisms:

- `time.int.selective-cohort-loss`
- `time.int.availability-censoring`
- `time.int.cohort-mix-shift`
- `time.int.traffic-mix-shift`
- `time.int.repeated-burden-gap`
- `time.int.multi-service-burden`
- `time.int.complaint-lag-association`
- `time.int.recovery-customer-experience-gap`
- `time.int.impact-exposure-gap`
- `time.int.commercial-context-confounding`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 112 --expand positive --output /tmp/aiku-temporal-112-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v112/definition.json --snapshot /tmp/aiku-temporal-112-dl-snapshot.json --overlay examples/evidence-calculation-v112/overlay.json --request examples/evidence-calculation-v112/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 112 --expand positive-ul --output /tmp/aiku-temporal-112-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v112/definition.json --snapshot /tmp/aiku-temporal-112-ul-snapshot.json --overlay examples/evidence-calculation-v112/overlay.json --request examples/evidence-calculation-v112/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v112/definition-silent.json --snapshot examples/evidence-calculation-v112/positive-silent.json --overlay examples/evidence-calculation-v112/overlay-silent.json --request examples/evidence-calculation-v112/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v112/definition-cohort.json --snapshot examples/evidence-calculation-v112/positive-cohort.json --overlay examples/evidence-calculation-v112/overlay-cohort.json --request examples/evidence-calculation-v112/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v112/definition-flapping.json --snapshot examples/evidence-calculation-v112/positive-flapping.json --overlay examples/evidence-calculation-v112/overlay-flapping.json --request examples/evidence-calculation-v112/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
