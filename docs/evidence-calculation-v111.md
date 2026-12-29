# v0.111 — Traffic, busy-hour capacity and calendar patterns

Definition 0.84.0; 40 newly implemented required routes. Temporal: **160/320 (50.0%)**, 40/80 hypotheses; overall **3,175/3,671 (86.5%)**, 790/914 complete hypotheses and 2319 distinct calculator IDs.

New mechanisms:

- `time.int.busy-hour-capacity-gap`
- `time.int.capacity-headroom-erosion`
- `time.int.quiet-hour-degradation`
- `time.int.diurnal-demand-shift`
- `time.int.weekday-weekend-shift`
- `time.int.seasonal-baseline-drift`
- `time.int.event-demand-surge`
- `time.int.business-residential-shift`
- `time.int.load-displacement`
- `time.int.fwa-home-time-degradation`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. Five anomaly populations maintain their own exact logical-source contracts. The recipes use current/reference context, bin and event identities, eligible counts, signed change comparisons, independently verified calendar and lineage context, explicit unknown outcome partitions, prospective forecast bounds, and known alternative explanations. Thresholds are illustrative, not operator policy. The reference implementation consumes normalized temporal statistics and verified upstream artifacts; it does not fit a forecasting model, estimate causal effects, identify an optimal change point, derive contractual obligations, select financial investments, or authorize actions. Overlapping qualified priority-score intervals indicate sensitivity to uncertainty, not an actual business rank. Forecast outcomes and warning classifications require qualified outcome maturity, complete applicable capture and no imputation of missing outcomes. A known preventive intervention is not evidence of a false-positive warning. NR represents dual-compatible hypotheses; real LTE/NR vendor mappings, privacy authorization and production validation are not claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `silent`, `cohort`, `flapping`.

## Replay

```bash
python scripts/build_temporal_calculation.py --release 111 --expand positive --output /tmp/aiku-temporal-111-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v111/definition.json --snapshot /tmp/aiku-temporal-111-dl-snapshot.json --overlay examples/evidence-calculation-v111/overlay.json --request examples/evidence-calculation-v111/request-dl.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_temporal_calculation.py --release 111 --expand positive-ul --output /tmp/aiku-temporal-111-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v111/definition.json --snapshot /tmp/aiku-temporal-111-ul-snapshot.json --overlay examples/evidence-calculation-v111/overlay.json --request examples/evidence-calculation-v111/request-ul.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v111/definition-silent.json --snapshot examples/evidence-calculation-v111/positive-silent.json --overlay examples/evidence-calculation-v111/overlay-silent.json --request examples/evidence-calculation-v111/request-dl-silent.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v111/definition-cohort.json --snapshot examples/evidence-calculation-v111/positive-cohort.json --overlay examples/evidence-calculation-v111/overlay-cohort.json --request examples/evidence-calculation-v111/request-dl-cohort.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v111/definition-flapping.json --snapshot examples/evidence-calculation-v111/positive-flapping.json --overlay examples/evidence-calculation-v111/overlay-flapping.json --request examples/evidence-calculation-v111/request-dl-flapping.json --pack knowledge/packs/temporal-intelligence --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```
