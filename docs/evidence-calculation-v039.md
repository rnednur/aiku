# v0.39 — control, random access and admission capacity evidence

The capacity calculation family definition 0.12.0 adds 40 exact required routes and 31 calculation identities. It preserves all 48 previous routes and their calculator IDs, criteria, source contracts and route digests. The pre-existing capacity pack 0.7.0 and capability catalog 0.10.0 are unchanged. The combined capacity family uses 29 logical synthetic source families.

| Hypothesis | Observation | Corroboration and discriminator |
|---|---|---|
| PDCCH capacity | Actual backlogged, control-deferred requests despite payload headroom | Independent actual CCE allocation and resolved contention; distinguish decode, unavailable payload symbols and demand |
| Aggregation-level pressure | Useful assignments per actual monitoring occasion fall as CCE per scheduled DCI rises | Reconciled assigned aggregation histogram and high eligible CCE occupancy; check candidate feasibility, reliability adaptation and changed occasions |
| Search-space constraint | Candidate failures despite aggregate available CCE | Actual eligible candidate and blocked-request counts under exact effective configuration; exclude decode impairment and absent demand |
| RACH contention | Contention-stage failure grows with actual shared-resource access demand | Actual post-response contention failure, distinct from preamble nondetection and response failure; check RF, duplicate collection and response scarcity |
| RACH opportunity pressure | Actual adverse access outcomes grow as attempts per usable occasion rise | Effective configured/usable/busy opportunity accounting plus explicit stage attribution; rule out access restrictions, mode mismatch and weak link |
| RACH response pressure | Detected preamble with response-stage failures and increased response wait | Independently reconciled explicit response scheduling/processing constraint and actual resource pressure; exclude nondetection, contention and deliberate restriction |
| Admission pressure | Explicit eligible admission rejects rise with independently scoped resource occupancy | Confirm explicit resource denial versus unsupported context, binding policy or signaling timeout |
| Context pressure | Matched access/admission failure despite moderate traffic-resource utilization | Independently verified context/processing resource occupancy and explicit denial, distinct from QoS, RACH and transport |
| Control-link impairment | Verified issued control assignment with resolved missing/delayed UE behavior | Independently corroborated actual decode impairment and weak-link context, with DRX, timing, collector and assignment eligibility controls |
| UL grant wait | Backlogged cohort's actual useful-grant wait increases | Reconciled actual request-to-assignment and assignment-to-useful-opportunity durations; check scope, decode, stale demand and power |

## Qualification

All measurements are invented, independently qualified already-normalized observations. Every route checks the exact source/version and predicate digests, scope/direction, matched observation context, unique per-bin lineage, type/unit, quality, completion, age, and denominator/partition consistency. A missing source or contradictory accounting yields unknown. Direction-specific UL grant predicates are unknown for DL; historical DL/UL saturation remains separately directed. The same DL or UL scope is used for all predicates in a run; neither physical transmission direction of every RACH substage nor a combined DL/UL radio budget is inferred from the scope. Authoritative applicable stage/measurement scope is an upstream qualification.

The new **control_access_anomaly** calculator uses explicitly resolved adverse request outcomes at an independently established relevant access/control/service boundary, with an independently reconciled eligible request count and usable traffic-resource denominator. It compares change in adverse share to the matched baseline without requiring a user-plane byte deficit. Historical capacity units retain the original byte-deficit symptom unchanged. Other resource accounting symptoms remain future work.

CCE availability is actual eligible aggregate CCE exposure for the qualified CORESET/monitoring definition; it is not inferred from configured bandwidth. Distinct assigned DCI counts and the fixed ordered aggregation-level histogram (1,2,4,8,16) must reconcile exactly to assigned CCEs. In search-space comparisons, candidate failures must be observed on actual applicable monitored requests with positive aggregate free CCE and no feasible candidate, not inferred from aggregate headroom. The independently qualified feasibility outcome is an input; candidate derivation, overlaps, blind-decode constraints and proprietary scheduling algorithms are not reconstructed here.

RACH stage accounting partitions distinct contention-based attempts into confirmed nondetection, detected but response-stage failure, response-observed contention failure, other resolved post-response failure, completed attempts and unresolved outcomes. Explicit follow-up is required; absent trace is not nondetection. The stage definitions apply to the particular qualified access procedure/measurement boundary, not a universal mapping of all two-step/four-step or contention-free procedures. Stage attribution and exact identity joins are upstream. Opportunity pressure separates actual applicable configured, usable and busy occasions, and response pressure requires a verified detected-preamble population and independently reconciled confirmed resource-related response outcomes.

Effective admission/context resource limits and actual occupied units must match the exact boundary; utilization alone cannot prove rejection. Explicit resource/context denial requires independent matched outcomes and may not exceed the corresponding observed rejection population. Different resource types or contexts must not be added together. Control-link failure requires actual issued assignments and resolved outcomes, not missing collector records. Grant-wait samples are observed and matched with exact duration conservation; no configured timer or scheduling recommendation is inferred.

All criteria are inherited illustrative thresholds from the earlier synthetic family; these are not standardized timer values, production thresholds or decisions. Qualification and applicable standards/vendor release mappings remain upstream. A discriminator bounds observed competing explanations; it cannot guarantee a unique cause. No collection, execution, parameter change, steering or network authorization is implemented.

## Reproducible coverage

| Scope | Required routes implemented | Fully implemented units | Calculator identities |
|---|---:|---:|---:|
| DL throughput | 140/140 | 34/34 | 74 |
| UL throughput | 203/203 | 48/48 | 105 |
| Capacity | 88/192 (45.8%) | 22/48 | 68 |
| Corpus | 431/3,671 (11.7%) | 104/914 (11.4%) | 247 |

The [15 scenarios](../examples/evidence-calculation-v039/expected-summary.json) isolate each new hypothesis and two prior saturation hypotheses; normal DL and UL support none. DL normal has six direction-inapplicable unknowns; UL normal has three. The incomplete scenario omits budget, demand, control, RACH, admission, processing and service sources and produces 83 unknown predicates. Earlier standalone definition replay is tested. These are implementation coverage and synthetic tests, not diagnostic accuracy metrics.

```sh
python scripts/build_capacity_calculation_v039.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v039/definition.json \
 --snapshot examples/evidence-calculation-v039/rach-contention.json \
 --overlay examples/evidence-calculation-v039/overlay.json \
 --request examples/evidence-calculation-v039/request-ul.json \
 --pack knowledge/packs/nr-capacity \
 --bindings examples/evidence-bindings/nr-capacity-v024-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.10.yaml
```

The report returns 88 exact typed traces, source digests and review-only assessment. Production vendor mapping, authoritative observation qualification, approved policy and pilot validation remain separate work.
