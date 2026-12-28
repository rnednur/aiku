# v0.53 — NR mobility: trajectory, steering and evidence quality (mobility complete)

Definition 0.26.0 adds 40 required routes and 30 calculator IDs across ten hypotheses, preserving prior targets and criteria. Mobility reaches **240/240 (100.0%)**, 60/60 complete hypotheses and 181 calculator IDs. Corpus: **1023/3,671 (27.9%)**, 252/914 complete hypotheses and 694 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Fast mobility | Speed from qualified displacement/time, matched failure rate comparison, stage duration versus actual overlap, location uncertainty, matched capability/load/traffic/RF. |
| Corner transition | Abrupt source decline at a matched corner, qualified overlap duration and target access; filter delay and location uncertainty bounded. |
| Corridor transition | Directed matched corridor, repeated passes, exposure-normalized failure difference, stage localization and independent coverage; exclude outage and route mix. |
| Load steering rejected | Conserved steering attempt outcomes and explicit rejection; actual target pressure, independently usable radio and policy/load freshness. |
| Load steering ineffective | Actual source load relief compared to qualified expected relief; transfer volume/retention and short residence, accounting and demand comparable; observed target service. |
| Boundary residual | Signed observed-minus-predicted failure rate on matched eligible exposure, qualified stage reconciliation, bounded location/policy/model calibration. |
| Denominator mismatch | Complete raw eligible attempts, unique transaction count and conserved outcomes compared with explicitly reported denominator; distinguish missing from zero. |
| Trace censoring | Complete independent opportunity inventory, conserved observed/missing downstream trace counts, independent capture-gap and clock/correlation evidence. Missing records are not actual network failure outcomes. |
| Pair concentration | Exposure-normalized directed pair failure difference against independently matched other sources, matched stage composition, unique attempts, target availability. |
| Mobility regression | Effective config-change interval and observed before/after deterioration, stage-specific delta and matched control difference-in-differences; check demand, availability, capability, reporting and seasonal mix. |

All 240 required evidence routes in the NR mobility pack now have an implemented synthetic calculator binding. This is structural coverage of the existing catalog, not proof of all real-world variants, causal attribution, live data integration or vendor compatibility. Matched controls, predicted values and qualification flags are required inputs from separately validated source adapters. The regression adjustment is descriptive, not a causal estimator without independently justified comparability. The trace-censoring recipe assesses capture quality rather than declaring missing downstream transactions failures.

Sixteen digest-pinned scenarios exercise the ten added mechanisms, earlier hypotheses, normal DL/UL, and incomplete/missing observations. The rules describe bounded, qualified synthetic branches, not exhaustive diagnoses or vendor-calibrated thresholds. Missing or contradictory data remain unknown. No vendor or internal mapping, production collection, control or execution is authorized.

```sh
python scripts/build_mobility_calculation.py --release 53 --check
python scripts/build_mobility_calculation.py --release 53 --expand fast-mobility --output /tmp/aiku-mob-53.json
aiku calculate-evidence --definition examples/evidence-calculation-v053/definition.json --snapshot /tmp/aiku-mob-53.json --overlay examples/evidence-calculation-v053/overlay.json --request examples/evidence-calculation-v053/request-dl.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
