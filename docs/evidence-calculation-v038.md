# v0.38 — initial NR capacity evidence calculations

The new independent capacity family uses definition 0.11.0, the exact pre-existing capacity binding and capability catalog 0.10.0, and 22 logical source families. It adds 48 of 192 required capacity predicate routes and 37 calculation identities, completing the first 12 of 48 capacity hypotheses. No prior knowledge unit, source contract, route, policy, calculator identity or throughput version is changed.

| Hypothesis | Observation | Corroboration and discriminator |
|---|---|---|
| DL demand saturation | Sustained actual high usable-resource utilization plus backlog and service deficit | Actual offered demand increases faster than delivery and queue age rises; bound independent retransmission, control and feed confounders |
| UL demand saturation | Actual backlog, high usable UL utilization and request wait | Useful delivery plateaus as offered demand rises; bound control, power, RF and unavailable-resource confounders |
| Busy-hour pressure | Repeated actual queued service deficit in independently identified high-demand day strata | Actual demand-equivalent resource requirement exceeds usable resource under high allocation across comparable distinct days; check outage, maintenance, mix and reporting |
| Off-peak pressure | Actual resolved deficits in verified windows outside usual busy patterns | Offered load per actual usable resource increases; check clock, maintenance and measurement definition |
| Connected density | Scoped connected-population increase and measured control or service delay | Actual active subset, independently reconciled context occupancy and control deferrals; stable sampling and resolved inactive population |
| Burst queue | Fine-grain tail queue age spikes despite moderate mean utilization | Continuous fine-grain queue conservation and brief saturated queue-growth windows; bound control failure, insist on active demand and sufficient resolution |
| Sector imbalance | Paired actual affected pressure, alternative usable headroom and backlog | Matched device, target RF and spatial overlap, and explicit joint eligible cohort; exclude unavailable/non-substitutable/uncovered demand |
| Band imbalance | Same direction and actual layer-pair usable headroom | Verified capability and target RF eligibility intersection; exclude availability, capability, policy and geography conflicts |
| Site imbalance | Paired actual affected pressure and candidate site usable headroom | Joint access, device, RF and usable path eligibility; exclude inaccessible nominal resource, unsuitable RF or spatial coverage |
| Latent capacity | Actual candidate usable spare resource with nearby backlogged demand | Joint actual resource admission, device, path and RF feasibility; exclude nontransferability |
| Demand shift | Actual offered-demand distribution changes over fixed ordered cells while usable resource remains stable | Independent matched demand, flow and mobility transition populations; exclude spillover, mix and reporting changes |
| Growth pressure | Actual offered demand and backlog exposure grow | Stable measured resource and payload productivity with declining conditional service margin; exclude outage, temporary event, reclassification or censored demand |

## Calculation semantics and limits

Every route checks the exact contract pins and source list. Each observation group requires independently qualified population/measurement context, per-bin lineage, completeness, type, unit, observation scope and age. The shared capacity symptom in this initial family is intentionally **limited to an increase in resolved service deficit**, using actual offered bytes, opening/closing queue, delivered bytes and confirmed discard conservation. It does not cover every possible capacity-accounting discrepancy; later capacity phases must add qualified discrepancy-specific symptom support without changing historical pins. Missing capture is unknown, not observed zero. A hypothesis is supported only when all required predicates are supported; a supported discriminator is not a causal exclusion guarantee.

One exact DL or UL scope is allowed per run. The direction-specific saturation predicates for the other direction return unknown, while the shared symptom is a direction-specific deficit observation. The DL and UL requests are separately digested, and a snapshot cannot be reused under a different direction or scope. The historical throughput families retain their original fixed direction and validation behavior.

Utilization is actual allocated usable traffic PRB-symbols divided by independently qualified actual available usable PRB-symbols, not configured bandwidth or nominal slot count. Current/reference exposure and applicable effective denominator definitions must be independently comparable. Useful delivery and new demand require a fixed payload boundary. RLC/HARQ accounting, actual eligibility, event matching, calibration, traffic-class normalization, selection of matched comparator intervals, availability, and denominator reconstruction are upstream tasks, not algorithms in this family.

A busy-hour calculation requires an independently qualified population of distinct comparable local day strata, not consecutive samples claimed as different days. The demand-equivalent resource requirement is an upstream calibrated comparison, not a physical NR scheduler estimate. Connected UEs can be inactive; connected-population changes alone do not establish capacity pressure. Burst comparison requires equal qualified fine-grain subwindows, actual successive queue continuity, and actual resolved queue conservation. The synthetic resolution limits are illustrative, not protocol timers.

Alternative pair identity and actual target feasibility are different from distance and nominal capacity. The independently identity-joined transferable cohort count must be within the feasible intersection bounds of individually complete per-dimension populations. The calculator checks those bounds and cross-predicate pair identity within explicitly contracted sources; it cannot derive the real UE intersection from marginal counts. Nominal headroom does not authorize steering, offload or investment. Real joint eligibility and actual usable resource adjudication remain upstream requirements. Low confounder shares are separate observations and do not prove a unique root cause.

Demand shift measures distinct offered demand across a fixed ordered pair, not merely served throughput. Growth margin is a conditional descriptive envelope: observed useful delivered bytes per allocated resource times available usable resource, less actual offered demand as a proportion of that envelope. Stable comparable observed productivity is required. This is not a capacity forecast, and linear extrapolation to unallocated resources in a real cell is not guaranteed.

## Fixtures and coverage

Illustrative criterion values include 90% high allocation, 70% backlogged exposure, 20 percentage-point service deficit increase, 25% demand growth, 10% comparator stability and confounder maximum, 30% alternative usable headroom, 50% verified eligible cohort, and 20 ms matched wait difference. These are arbitrary test criteria, not standardized or recommended production thresholds.

The fixtures use two pinned requests, [DL](../examples/evidence-calculation-v038/request-dl.json) and [UL](../examples/evidence-calculation-v038/request-ul.json). Twelve isolated cases each fully support only the named hypothesis; normal DL and UL cases support none and each has three direction-inapplicable unknowns. The incomplete case omits budget, demand, capability, RF and service sources and produces 46 unknown predicates. See [expected states](../examples/evidence-calculation-v038/expected-summary.json).

| Scope | Implemented required routes | Complete hypotheses | Calculator identities |
|---|---:|---:|---:|
| NR DL throughput | 140/140 | 34/34 | 74 |
| NR UL throughput | 203/203 | 48/48 | 105 |
| NR capacity | 48/192 | 12/48 | 37 |
| Entire corpus | 391/3,671 (10.7%) | 94/914 (10.3%) | 216 |

```sh
python scripts/build_capacity_calculation_v038.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v038/definition.json \
 --snapshot examples/evidence-calculation-v038/ul-demand-saturation.json \
 --overlay examples/evidence-calculation-v038/overlay.json \
 --request examples/evidence-calculation-v038/request-ul.json \
 --pack knowledge/packs/nr-capacity \
 --bindings examples/evidence-bindings/nr-capacity-v024-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.10.yaml
```

The result has 48 traces, exact source digests and review-only replay. No collection, real network command, automatic change, capacity forecast or execution is authorized. Implemented route coverage is not production-validated diagnostic accuracy. Future capacity phases can address control and RACH pressure, overhead/retransmission taxes, capability/layer eligibility, allocation, QoS and residual/accounting differences.
