# v0.57 — NR reliability: PDU sessions, QoS flows and bearer establishment

Definition 0.30.0 adds 40 required routes and 30 calculator IDs across ten hypotheses. Reliability reaches **160/248 (64.5%)**, 40/62 complete hypotheses and 121 calculator IDs. Corpus: **1,183/3,671 (32.2%)**, 292/914 complete hypotheses and 815 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Session eligibility | Matched requested service cohort rejection excess; authorized reason-class and eligibility policy; matched device, RAN admission and SMF latency. |
| PDU session reject | Actual explicit linked reject and qualified reason metadata, distinct from absent response and later resource setup. |
| PDU response missing | Confirmed core request, applicable deadline, pending core/RAN progression, no explicit reject, duplicate or missing capture. |
| Core transaction delay | Qualified transaction elapsed time and dependency interval, service deficit and matched transport, policy, authentication, clock and load controls. |
| Initial context failure | Explicit NGAP initial context failure and RAN stage status, prior NAS delivery and separate session/F1 outcomes. |
| PDU resource failure | Conserved requested/successful/failed session ledger, RAN resource outcome and matching session, independent admission and UP establishment. |
| QoS partial failure | Conserved requested/successful/failed flow ledger, successful session with some successful flows, resource and QoS profile evidence, unique flow identities. |
| E1 bearer failure | Explicit outcome matched to applicable E1 bearer setup and session, split topology, distinct NG and downstream DRB failures. |
| DRB configuration failure | Conserved requested/sent/received/applied/completed bearer counts; actual radio reconfiguration gap and prior session acceptance. |
| User plane unreachable | Positive eligible demand in both directions after signaling success, independently qualified packet delivery and tunnel boundary; separate application/DNS/policy/test limitation. |

These calculations localize selected, bounded branches rather than infer vendor cause codes or execute probes. Requested service and context identities are synthetic pseudonymous tokens. Required policy/eligibility meanings and packet test applicability must be independently attested by source adapters.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 57 --check
python scripts/build_reliability_calculation.py --release 57 --expand session-eligibility --output /tmp/aiku-rel-57.json
aiku calculate-evidence --definition examples/evidence-calculation-v057/definition.json --snapshot /tmp/aiku-rel-57.json --overlay examples/evidence-calculation-v057/overlay.json --request examples/evidence-calculation-v057/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
