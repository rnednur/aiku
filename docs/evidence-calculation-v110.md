# v0.110 — Interruption, alarm lifecycle and recovery

Definition 0.83.0; 40 newly implemented required routes. Temporal: **120/320 (37.5%)**, 30/80 hypotheses; overall **3,135/3,671 (85.4%)**, 780/914 complete hypotheses and 2289 distinct calculator IDs.

New mechanisms:

- `time.int.alarm-flapping`
- `time.int.false-flap-reporting`
- `time.int.duplicate-alarm-events`
- `time.int.alarm-service-divergence`
- `time.int.burst-degradation`
- `time.int.periodic-interruption`
- `time.int.recurrent-service-interruption`
- `time.int.outage-duration-gap`
- `time.int.partial-recovery`
- `time.int.recovery-lag-gap`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 110 --expand positive --output /tmp/aiku-temporal-110-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v110/definition.json --snapshot /tmp/aiku-temporal-110-dl-snapshot.json --overlay examples/evidence-calculation-v110/overlay.json --request examples/evidence-calculation-v110/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 110 --expand positive-ul --output /tmp/aiku-temporal-110-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v110/definition.json --snapshot /tmp/aiku-temporal-110-ul-snapshot.json --overlay examples/evidence-calculation-v110/overlay.json --request examples/evidence-calculation-v110/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v110/definition-silent.json --snapshot examples/evidence-calculation-v110/positive-silent.json --overlay examples/evidence-calculation-v110/overlay-silent.json --request examples/evidence-calculation-v110/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v110/definition-cohort.json --snapshot examples/evidence-calculation-v110/positive-cohort.json --overlay examples/evidence-calculation-v110/overlay-cohort.json --request examples/evidence-calculation-v110/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v110/definition-flapping.json --snapshot examples/evidence-calculation-v110/positive-flapping.json --overlay examples/evidence-calculation-v110/overlay-flapping.json --request examples/evidence-calculation-v110/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
