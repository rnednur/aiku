# v0.51 — NR mobility: handover failure and radio-link recovery

Definition 0.24.0 adds 40 required routes and 30 calculator IDs across ten hypotheses, preserving prior targets and criteria. Mobility reaches **160/240 (66.7%)**, 40/60 complete hypotheses and 121 calculator IDs. Corpus: **943/3,671 (25.7%)**, 232/914 complete hypotheses and 634 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Too late | Source RLF before command, viable eligible alternative, report/recovery association and bounded decision versus preparation evidence. |
| Too early | Failure inside the explicitly applicable post-HO interval, return to original source, independently viable source and impaired target, no access/admission/outage impairment. |
| Wrong target | Recovery to an explicitly distinct eligible third cell, matched region and independent relative radio quality; resolved identities. |
| Ping-pong | Successful A-B-A sequence within configured residence criterion, repeated short returns, no reverse travel, deliberate steering or reestablishment. |
| Dominance oscillation | Repeated rank crossings with independent matched track and comparable quantity; report counts distinct from completed mobility. |
| DL RLF | Independently impaired DL, actual qualified RLM expiry and counter/timer accounting; distinguish beam, access and mobility expiry. |
| UL/access RLF | Actual failed access and exhausted RLC retry evidence preceding failure, UL power margin and receive quality; separate DL RLM and T304. |
| Beam RLF | Actual beam failure and unsuccessful recovery before RLF, independently impaired candidate beam, distinct from unrelated mobility and DL timer failure. |
| Reestablishment failure | Attempted recovery without completion, service opportunity, successful access followed by explicit context/security rejection; no inference from absent trace. |
| No viable neighbor | Complete eligible candidate measurement and independent survey, reconciled zero viable candidates, explicit scan and relation coverage. |

Sixteen digest-pinned scenarios exercise the ten added mechanisms, earlier hypotheses, normal DL/UL, and incomplete/missing observations. The rules describe bounded, qualified synthetic branches, not exhaustive diagnoses or vendor-calibrated thresholds. Missing or contradictory data remain unknown. No vendor or internal mapping, production collection, control or execution is authorized.

```sh
python scripts/build_mobility_calculation.py --release 51 --check
python scripts/build_mobility_calculation.py --release 51 --expand late-handover --output /tmp/aiku-mob-51.json
aiku calculate-evidence --definition examples/evidence-calculation-v051/definition.json --snapshot /tmp/aiku-mob-51.json --overlay examples/evidence-calculation-v051/overlay.json --request examples/evidence-calculation-v051/request-dl.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
