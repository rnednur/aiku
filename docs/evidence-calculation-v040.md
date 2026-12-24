# v0.40 — NR capacity resource consumption and efficiency

The capacity calculation family definition 0.13.0 adds 36 exact required predicate routes and 28 distinct calculator identities. All 88 earlier route pins and illustrative criteria remain unchanged. The underlying catalog, bindings and capacity pack are unchanged.

| Hypothesis | Observation | Corroboration and discriminator |
|---|---|---|
| HARQ retransmission tax | Sustained high actual usable traffic-resource utilization with falling distinct delivered bits per allocation | Reconcile first/repeat resource ownership against independent HARQ accounting and matched repeat/link observations; distinguish RLC, control overhead and offered workload |
| RLC repeat tax | Increasing repeated RLC workload per unique upper-layer delivered byte | Reconcile original/repeated workload and actual associated resource allocation excluding HARQ-only repeats; bound duplicate, physical repeat and measurement-layer confounders |
| Rank mix | Lower resource-weighted scheduled layer mix with reduced useful efficiency | Compare efficiency and weighted layers in matched link/traffic strata, reconciling aggregate histograms; distinguish MCS, HARQ and rank-definition mismatch |
| MCS mix | Lower resource-weighted scheduled MCS index with reduced useful efficiency | Compare actual efficiency within matched rank/resource/successful-decode strata under identical applicable table; distinguish adaptation, retries and table mismatch |
| Overhead expansion | Rising exclusive non-payload occupancy and falling nominal-resource efficiency | Reconcile control/reference/reserved resource partitions, separate HARQ repeat ownership; independently check denominator and double-count exclusions |
| Usable symbol loss | Fewer available traffic PRB-symbols on a comparable nominal grid with falling delivered capacity | Reconcile independently observed effective configured/usable exposure; distinguish changed grid definition and retransmission-only efficiency loss |
| Edge load cost | Weak-link active cohort resource share exceeds its useful payload share | Check elevated relative resource cost on demand/feature-matched cohorts; distinguish expected coverage service cost, interference, priority and scheduler disparity |
| Allocation disparity | Comparable backlogged cohorts show unequal useful allocation and delivery | Reconcile paired allocation distributions and opening/offered/delivered/discard/closing queue accounting; distinguish intentional priority, capability and RF feasibility |
| Unused carrier aggregation | Backlogged CA-eligible scope with low secondary contribution and actual secondary headroom | Partition actual eligible opportunities into inactive, active-unscheduled, scheduled-no-useful-payload and useful; exclude capability, deliberate restriction, inactivity, power and target RF |

## Qualification and interpretation

All observations are fabricated, independently prequalified and normalized. Every predicate uses only its contracted sources, exact pins, context and aligned per-bin lineage, with complete observations and explicit units. Missing, contradictory, incompletely resolved or noncomparable evidence is unknown. Measurements are exact rational arithmetic; criteria and three 300-second bins are inherited illustrative fixture values, not operator thresholds or 3GPP requirements. Unknown is not false.

A new shared resource-efficiency symptom compares the independently qualified share of actual resource/service distribution discrepancies with the approved matched reference. The budget and service sources must agree on actual allocated resource and eligible observation count. It reports distinct delivered bits per resource descriptively; it does not require high utilization or declare a fault. Earlier byte-deficit and control/access symptom definitions are unchanged.

Resource ownership must be exclusive and conserve the applicable total. HARQ first/repeat PRB-symbol ownership is not a count of transport blocks and does not itself identify cause. RLC repeated bytes include only observed RLC workload, not PHY-only repetition; their attributed resource excludes physical repeats. Nominal directional grid, actual usable traffic resources and actually allocated resource are different denominators. The overhead partition describes exclusive already-qualified control/reference/reserved exposure in the applicable PRB-symbol accounting abstraction, not a universal resource-element model. More granular RE attribution, mixed ownership and native counter conversion remain upstream. A usable-symbol reduction is assessed against matched nominal grid and direction; it is not a forecast of peak rate.

Rank observations use the scheduled-layer distribution 1–8, with only actual eligible layers present. MCS observations use the exact independently qualified ordered MCS table and index bins 0–31, with only supported scheduled data entries present. Resource-weighted indices are descriptive ordinal mix summaries, not linear spectral efficiency, transport-block size or a comparison between different tables. Conditional cohort distributions must reconcile the aggregate scheduled observation. Actual rank/MCS applicability, successful-decode cohort selection, link/traffic matching and sample independence are upstream; there is no PHY or scheduler reconstruction.

Edge and allocation comparisons use two ordered qualified cohorts, not arbitrary user groups or a complete fairness metric. Allocation comparisons use actual comparable exposure and observed backlog; sample sums and queue byte outcomes must reconcile. Relative edge cost alone is not anomalous: the discriminator retains expected coverage-service and policy explanations. CA opportunity qualification is direction- and combination-specific; a configured carrier or nominal headroom alone is not a useful transmission opportunity. Primary/secondary distinct delivery accounting and secondary resource eligibility must be established upstream. The route checks observed stages, not carrier activation commands.

These are descriptive evidence comparisons, not causal proof, operational forecast or intervention authorization. Vendor mappings, approved criteria, actual normalization, feature/release applicability and field validation are separate work.

## Coverage and replay

| Scope | Required routes implemented | Fully implemented units | Calculator identities |
|---|---:|---:|---:|
| DL throughput | 140/140 | 34/34 | 74 |
| UL throughput | 203/203 | 48/48 | 105 |
| Capacity | 124/192 (64.6%) | 31/48 | 96 |
| Corpus | 467/3,671 (12.7%) | 113/914 (12.4%) | 275 |

The combined capacity family covers 32 logical source families. The [14 synthetic scenarios](../examples/evidence-calculation-v040/expected-summary.json) include nine new isolated cases, two previous control/access cases, normal DL and UL, and incomplete capture. Previous standalone replay and exact route pins remain tested. This is implemented calculation coverage, not diagnostic accuracy or field validation.

```sh
python scripts/build_capacity_calculation_v040.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v040/definition.json \
 --snapshot examples/evidence-calculation-v040/retransmission-tax.json \
 --overlay examples/evidence-calculation-v040/overlay.json \
 --request examples/evidence-calculation-v040/request-ul.json \
 --pack knowledge/packs/nr-capacity \
 --bindings examples/evidence-bindings/nr-capacity-v024-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.10.yaml
```

The report provides 124 exact typed traces and a review-only assessment. Collection and execution authorization remain false.
