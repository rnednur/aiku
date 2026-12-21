# NR capacity, congestion and scheduler research pack (v0.7.0)

48 draft hypotheses across six mechanism groups. Each unit contains three case-specific composite evidence requests, a shared symptom, three competing hypotheses, public mechanism provenance, a read-only investigation and a validation criterion. The 148 flag definitions include the shared symptom and three research controls. No vendor-specific configuration, live access or changes.

This collection differs from the DL/UL throughput packs: the analytical unit is a cell, carrier group, directed alternative, workload cohort, or shared resource pool rather than an individual throughput limitation. Public standards establish protocol and performance-measurement context, not the authored engineering inference.

## Investigation model

1. Establish actual usable resource-time, direction, cohort, offered demand, queue and delivered new-payload scope. A high PRB percentage does not establish congestion, and a low PRB percentage does not establish latent capacity.
2. Decompose radio productivity into new data, repeated transmissions, spatial/coding mix, reference/control overhead and opportunity constraints with explicit denominators.
3. Compare allocation among genuinely eligible backlogged cohorts; verify actual QoS scope and control/RACH stages. Standards do not describe proprietary scheduler heuristics or safe tuning values.
4. Examine sector/band/site alternatives with capability, RF feasibility, admission, demand and transport constraints; spare PRBs alone do not prove transferable traffic.
5. Normalize temporal and aggregation semantics. Prediction residuals and pre/post differences remain hypotheses; field controls and independent simulation would be needed before recommendations.

## Unit inventory

### Demand and effective resource capacity

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [dl-demand-saturation](units/dl-demand-saturation.yaml) | Cell-wide DL demand persistently exceeds useful radio service | 28.552, 38.214, 38.300 |
| [ul-demand-saturation](units/ul-demand-saturation.yaml) | Cell-wide UL demand persistently exceeds useful grant capacity | 28.552, 38.214, 38.321 |
| [busy-hour-pressure](units/busy-hour-pressure.yaml) | Repeated demand-aligned busy-period congestion | 28.552, 38.300, 38.321 |
| [offpeak-pressure](units/offpeak-pressure.yaml) | Congestion outside typical busy period reflects local resource or demand change | 28.552, 38.300, 38.214 |
| [connected-density](units/connected-density.yaml) | High connected count is not equivalent to simultaneous active demand | 28.552, 38.300, 38.331 |
| [usable-symbol-loss](units/usable-symbol-loss.yaml) | Usable DL or UL traffic-symbol budget declines relative to planning assumption | 38.213, 38.214, 38.211 |
| [carrier-unavailability](units/carrier-unavailability.yaml) | Temporary carrier or layer unavailability raises load on surviving resources | 38.300, 38.331, 28.552 |
| [overhead-expansion](units/overhead-expansion.yaml) | Increased non-payload resource use reduces effective capacity | 38.211, 38.213, 38.214 |

### Radio efficiency and workload mix

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [retransmission-tax](units/retransmission-tax.yaml) | HARQ retransmission workload consumes shared capacity under demand | 38.214, 38.321, 28.552 |
| [rlc-repeat-tax](units/rlc-repeat-tax.yaml) | RLC recovery overhead increases radio workload beyond new offered data | 38.322, 38.321, 28.552 |
| [rank-mix](units/rank-mix.yaml) | Spatial-layer mix changes aggregate resource productivity | 38.214, 38.306, 28.552 |
| [mcs-mix](units/mcs-mix.yaml) | Scheduled modulation and coding distribution reduces resource productivity | 38.214, 38.215, 28.552 |
| [edge-load-cost](units/edge-load-cost.yaml) | Weak-radio cohorts consume disproportionate resources per delivered byte | 38.214, 38.215, 28.552 |
| [cohort-mix](units/cohort-mix.yaml) | Aggregate capacity efficiency shifts with eligible user composition | 28.552, 38.306, 38.214 |
| [direction-mismatch](units/direction-mismatch.yaml) | Cell traffic demand direction does not match usable directional capacity | 38.213, 38.214, 38.300 |
| [efficiency-residual](units/efficiency-residual.yaml) | Delivered spectral-efficiency discrepancy remains after resource and workload normalization | 38.214, 28.552, 38.215 |

### Scheduler and service distribution

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [allocation-disparity](units/allocation-disparity.yaml) | Backlogged comparable cohorts receive unequal useful radio service | 38.300, 38.214, 23.501 |
| [qos-contention](units/qos-contention.yaml) | Simultaneous service classes compete for constrained radio resources | 23.501, 38.300, 28.552 |
| [gbr-shortfall](units/gbr-shortfall.yaml) | Admitted GBR flow demand exceeds delivered service objective under pressure | 23.501, 38.300, 28.552 |
| [ambr-mix](units/ambr-mix.yaml) | Rate ceilings can mask demand response in aggregate capacity trials | 23.501, 38.300, 28.552 |
| [burst-queue](units/burst-queue.yaml) | Short demand bursts create service delays despite modest interval-average load | 38.321, 38.300, 28.552 |
| [dl-buffer-starvation](units/dl-buffer-starvation.yaml) | DL scheduler lacks data despite downstream demand | 38.300, 38.401, 28.552 |
| [ul-grant-wait](units/ul-grant-wait.yaml) | Backlogged UL population experiences persistent grant access delays | 38.321, 38.213, 38.214 |
| [application-demand](units/application-demand.yaml) | Offered traffic is insufficient to exercise apparent spare capacity | 28.552, 38.321, 23.501 |

### Control, access and admission

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [control-capacity](units/control-capacity.yaml) | PDCCH control availability limits aggregate scheduling under demand | 38.213, 38.331, 28.552 |
| [aggregation-level-pressure](units/aggregation-level-pressure.yaml) | Higher PDCCH aggregation resource cost reduces available control assignments | 38.213, 38.211, 38.331 |
| [searchspace-constraint](units/searchspace-constraint.yaml) | Configured PDCCH candidates or monitoring occasions constrain assignment opportunities | 38.213, 38.331, 38.306 |
| [control-link-impairment](units/control-link-impairment.yaml) | Control-channel decoding difficulty mimics control resource congestion | 38.213, 38.331, 38.215 |
| [rach-opportunity-pressure](units/rach-opportunity-pressure.yaml) | Random access opportunity scarcity drives access waiting or failure | 38.321, 38.331, 38.213 |
| [rach-contention](units/rach-contention.yaml) | Contention-based access competition causes excess access work | 38.321, 38.331, 38.213 |
| [rach-response-pressure](units/rach-response-pressure.yaml) | Access responses or follow-on scheduling constrain access completion | 38.321, 38.213, 38.331 |
| [admission-pressure](units/admission-pressure.yaml) | Admission denies new eligible service when capacity or context is constrained | 38.300, 38.413, 23.501 |

### Multi-cell and carrier-group capacity

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [sector-imbalance](units/sector-imbalance.yaml) | Neighboring sectors have unequal demand-to-effective-capacity pressure | 38.300, 28.552, 38.215 |
| [band-imbalance](units/band-imbalance.yaml) | Carrier layers carry unequal demand relative to their eligible capacity | 38.300, 38.306, 28.552 |
| [site-imbalance](units/site-imbalance.yaml) | Nearby sites show unequal pressure but may not have substitutable capacity | 38.300, 28.552, 38.215 |
| [band-eligibility](units/band-eligibility.yaml) | Spare frequency-layer capacity is inaccessible to a significant demand cohort | 38.306, 38.331, 38.300 |
| [carrier-aggregation-unused](units/carrier-aggregation-unused.yaml) | CA-capable busy cohort does not realize feasible multi-carrier capacity | 38.306, 38.331, 38.321, 38.214 |
| [spillover](units/spillover.yaml) | Load migrates from constrained or unavailable cell into surviving neighbors | 38.300, 28.552, 38.423 |
| [latent-capacity](units/latent-capacity.yaml) | Observed radio headroom may be commercially or technically unrealizable | 38.300, 28.552, 38.306 |
| [smallcell-offload](units/smallcell-offload.yaml) | Small-cell headroom fails to absorb eligible macro traffic | 38.300, 38.423, 28.552 |

### Capacity evidence, demand evolution and non-radio constraints

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [context-pressure](units/context-pressure.yaml) | Connected UE or bearer context occupancy constrains access before PRB exhaustion | 38.300, 38.401, 38.413 |
| [transport-feed](units/transport-feed.yaml) | Non-radio transport or processing supply limits schedulable service | 38.401, 38.300, 28.552 |
| [denominator-change](units/denominator-change.yaml) | PRB percentage variation arises from a changed available-resource denominator | 28.552, 38.214, 38.300 |
| [aggregation-alias](units/aggregation-alias.yaml) | Interval or carrier aggregation hides short peaks or creates misleading capacity comparisons | 28.552, 38.214 |
| [demand-shift](units/demand-shift.yaml) | Observed offered traffic migrates across geography or time without equivalent capacity change | 28.552, 38.300, 37.320 |
| [growth-pressure](units/growth-pressure.yaml) | Sustained offered-demand growth consumes capacity headroom | 28.552, 38.300 |
| [headroom-residual](units/headroom-residual.yaml) | Predicted capacity margin differs from observed qualified service margin | 28.552, 38.214, 38.300 |
| [capacity-regression](units/capacity-regression.yaml) | Resource or service deterioration follows a documented relevant change | 38.300, 28.552, 38.331 |

## Try the synthetic fixtures

```sh
aiku validate knowledge/packs/nr-capacity
aiku search knowledge/packs/nr-capacity --observation knowledge/packs/nr-capacity/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-capacity --observation knowledge/packs/nr-capacity/example-observation.yaml --unit nr.cap.dl-demand-saturation
```

The example and nine additional fixtures assert constructed flags; they exercise deterministic retrieval, tri-state assessment and blocker behavior, not field diagnostic accuracy. See [public research profile](../../../docs/public-research-packs.md).
