# v0.59 — NR reliability: chronic faults, alarm lifecycle and recovery intelligence

Definition 0.32.0 adds 40 required routes and 30 calculator IDs across ten hypotheses. Reliability reaches **240/248 (96.8%)**, 60/62 complete hypotheses and 181 calculator IDs. Corpus: **1,263/3,671 (34.4%)**, 312/914 complete hypotheses and 875 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Cell service loss | Verified operational unavailability and exposure-normalized matched service deficit, independent eligible UE/neighbor comparison, no planned inactivity, missing collection or zero demand. |
| Partial site loss | Conserved expected/available/unavailable resources, affected subset with other resources usable, disjoint locally delivered/migrated traffic ledger, correct inventory and intended resource state. |
| Shared dependency failure | Matched exposed/control service object impairment difference with independently observed actual mapped dependency and aligned affected subset, exclude load, RF and maintenance. |
| Alarm-heavy service | Exposure-normalized distinct alarm episode increase, notification deduplication, independent service deficit aligned with matched episodes; no attribution from severity alone. |
| Genuine alarm flapping | Independently qualified ordered alternating raise/clear events, conserved initial/final state and notification classes, actual aligned operational transitions and service impact. |
| Alarm artifact | Apparent changes reconciled to duplicate, acknowledgement or replay notifications; no actual raise/clear transition, independent stable state and complete capture. |
| Silent degradation | Sustained matched service deficit and independently corroborated deficit, explicitly zero actionable matched alarms only inside complete verified alarm scope; denominator, season, demand and planned-change controls. |
| Chronic degradation | Complete expected historical windows and recurring adverse-window fraction versus matched approved baseline; independent affected-window count, cohort/season/demand controls; no universal duration. |
| Intermittent fault | Distinct ordered observed failures and recoveries separated by a positive normal interval, independent transaction and active demand evidence; bounded two-episode synthetic branch. |
| Recovery not restored | Actual alarm/state restoration, elapsed qualified recovery deadline, persistent service deficit and independently observed access/session/traffic gaps; exclude lag, unrelated subsequent faults and low demand. |

Alarm lifecycle inputs are independently normalized, deduplicated and ordered by authorized adapters, not raw trace ingestion. An order/alternation attestation is mandatory and arithmetic conserves counts; it does not replace raw alarm-ID/event-time parsing. Historical-window and service comparisons use approved matched scope and illustrative criteria, not a universal chronic-fault definition. For alarm artifacts, the availability/fault-evidence discrepancy can be supported while independent service discrepancy remains zero. Two remaining hypotheses (regression after a change, trace censoring) are reserved for v0.60.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 59 --check
python scripts/build_reliability_calculation.py --release 59 --expand cell-service-loss --output /tmp/aiku-rel-59.json
aiku calculate-evidence --definition examples/evidence-calculation-v059/definition.json --snapshot /tmp/aiku-rel-59.json --overlay examples/evidence-calculation-v059/overlay.json --request examples/evidence-calculation-v059/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
