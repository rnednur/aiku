# v0.58 — NR reliability: retainability and shared signaling dependencies

Definition 0.31.0 adds 40 required routes and 30 calculator IDs across ten hypotheses. Reliability reaches **200/248 (80.6%)**, 50/62 complete hypotheses and 151 calculator IDs. Corpus: **1,223/3,671 (33.3%)**, 302/914 complete hypotheses and 845 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Intentional release | Matched release-rate increase, positive offered service remains delivered, actual intended inactivity and restoration opportunity; no abnormal release or changed scope. |
| Abnormal UE release | Matched unexpected release and active service interruption, radio/core context status, exclude normal inactivity/planned mobility/requested release. |
| Abnormal session release | Actual active session loss and service consequence, session-specific matching and cause, separate idle or unrelated flow changes. |
| Radio delivery exhaustion | Actual applicable RLC AM exhaustion indication and configured limit, ordered radio impairment, matched bearer and service; not HARQ retries alone. |
| RRC recovery failure | Actual RLF, applicable recovery opportunity and elapsed deadline, context retrieval and access stage, service impact, no unrelated session. |
| NG association gap | Exposure-normalized matched affected/control groups, actual NG disruption and reset scope, validated endpoint/topology and independent RF. |
| F1 association loss | Exposure-normalized group difference with actual F1 disruption, independently qualified endpoint/topology/split context, exclude shared power/RF event. |
| E1 association loss | Shared E1 disruption and bearer-level exposure comparison, endpoint/scope matching; separate NG and independent tunnel failures. |
| Recurrent bearer recovery | Distinct matched failure/restoration cycles, independent service delivery and signaling, complete unique event ledger, active demand. |
| Release denominator | Complete raw eligible and abnormal counts, observed reported denominator/numerator, signed discrepancy with matched reference and normal independent service outcomes. |

For intentional release and denominator mismatch, the synthetic symptom is an independently observed discrepancy in the availability/fault-evidence source, not actual service deterioration. The service symptom remains unchanged in those scenarios. Existing fixture digests are preserved. The new snapshot schema accommodates the exact registry's field count when above the earlier 1,024-field cap.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 58 --check
python scripts/build_reliability_calculation.py --release 58 --expand intentional-release --output /tmp/aiku-rel-58.json
aiku calculate-evidence --definition examples/evidence-calculation-v058/definition.json --snapshot /tmp/aiku-rel-58.json --overlay examples/evidence-calculation-v058/overlay.json --request examples/evidence-calculation-v058/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
