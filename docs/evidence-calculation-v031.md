# v0.31 — Direction-qualified interference, timing and mobility calculations

This release implements **24 additional exact required predicates and 12 new operations**, bringing the NR DL throughput calculation family to 106/140 required predicates (75.7%), 26/34 complete units and 57 allowlisted calculators. The 20 normalized source families add interference, synchronization and topology to the previous 17. Across the unchanged corpus, 106/3,671 required predicates (2.9%) now have implemented deterministic calculation routes. All 914 units, 3,671 logical routes and prior calculation target pins remain unchanged. Logical coverage is not physical data-source or diagnostic accuracy coverage.

The [v0.31 definition](../examples/evidence-calculation-v031/definition.json) is version 0.4.0. It retains the exact 82 prior target pins, schema-constrained criteria and allowlisted operation versions. The expanded definition schema supports up to 140 targets; it reuses the v0.30 snapshot schema, including its 64 typed fields per bin limit. See [v0.28](evidence-calculation-v028.md), [v0.29](evidence-calculation-v029.md) and [v0.30](evidence-calculation-v030.md) for the common exact scoped provenance, replay and unknown-evidence contracts.

## Six new complete units

| Unit | New operations and applicable evidence |
|---|---|
| Interference | `sinr_low`: median matched serving SINR drops. `rsrp_stable`: absolute matched serving RSRP median change is small. `neighbor_load_correlation`: within-bin paired load/SINR and load/undesired-energy comparisons for independently identified co-channel neighbors, with matched serving load, demand and location. |
| TDD cross-link | `tdd_pattern_mismatch`: sustained actual common-grid opposite-direction opportunities among victim DL symbols. `opposite_direction_overlap`: excess independently observed victim DL interference during actual co-channel neighbor UL emissions versus non-overlap receive opportunities. Reuses SINR drop. |
| DRX latency | `drx_monitoring_gaps`: excess missed/delayed DL grants during actual independently matched non-monitoring vs monitoring intervals in backlogged UE context. Reuses demand and grant waits. |
| Measurement gaps | `measurement_gaps_align`: excess joint delivery and grant interruption in actual qualified gap intervals versus matched non-gap intervals, excluding unrelated mobility interruptions. `measurement_gap_configured`: effective gap configuration and complete capability decoding show applicable serving interruption. |
| Handover interruption | `ho_interruption_align`: excess actual packet-delivery interruptions in qualified serving-change intervals vs matched non-event intervals. `ho_rate_elevated`: completed serving changes per eligible mobility UE-hour increases relative to matched baseline. |
| Ping-pong | `pingpong_elevated`: fraction of distinct outward changes returning to prior cell within the illustrative window increases. Reuses handover interruption. `mobility_low`: sustained low physical movement after accounting for measurement uncertainty, qualified against the affected mobility-event cohort. |

All six use the existing exact goodput symptom, and reuse prior demand/wait calculations where routed. Every required predicate in each unit is explicitly pinned. The 26 complete units are not guaranteed diagnosable from deployed data; they are executable from independently qualified inputs.

## Distinguishing the mechanisms

### RF, neighbor load and TDD

Compare dB SINR medians and dBm RSRP medians under the same actual signal type, matched reference/measurement context and qualified RF, UE/location and resource stratum. No addition or averaging of logarithmic powers as linear watts. A low SINR with stable RSRP is not sufficient to identify the source of interference.

For each bin, reconcile all paired sample lengths and unique lineage across RF, interference, scheduling, demand, topology and spatial sources. Require plausible actual co-channel neighbor identity, variation in candidate load, independently matched location and constrained variation in serving-load and backlog fractions. Compute exact Pearson covariance sign and squared correlation of neighbor load against serving SINR and undesired energy. A bin meets this illustrative criterion only when SINR correlation is negative, undesired-energy correlation is positive, and both squared correlations reach the configured squared threshold; the result requires sustained qualifying bins. This measures co-variation, not causal effect, independence, statistical significance or an inferred neighbor interference matrix. Constant or insufficient inputs, unmatched context, or missing records are unknown.

The TDD pilot covers **DL victims** and actual neighboring **UL transmissions** in the overlapping resources; it does not conflate the opposite UL-victim direction or imply synchronization faults from nominal TDD configuration. The normalized paired direction vectors use 0 for known guard/unavailable, 1 DL and 2 UL. The actual emission vector uses 0 for known no emission, 1 DL transmission, and 2 UL transmission. Unresolved flexible symbols or unknown transmission are not encoded as zero; they require unqualified observations. Validate independently resolved identities, common frequency/symbol grid, clock-lineage and calibrated relative clock uncertainty. The effective configured and observed patterns must reconcile for mismatch. This only establishes an opportunity. The actual overlap predicate additionally requires independently observed victim DL receive opportunities, observed neighbor UL emission and actual direction-qualified interference outcomes; observed emissions must agree with the effective grid. A nominal pattern mismatch alone cannot satisfy it. No part of this code reconstructs RRC pattern or actual RF overlap from raw traces.

### Conditional interval comparisons

For TDD actual overlap, DRX, measurement gaps and handovers, let E be the number of distinct eligible event-state intervals, N their disjoint matched non-event count, A the observed impaired event intervals, and B impaired non-event intervals. The exact excess is A/E - B/N. Require both groups to have minimum sample support in **every** expected bin and validate all count bounds and cross-source agreement. Compute pooled fractions using sums, not an average of bin ratios; also compare the sustained qualifying-bin fraction. If pooled and sustained decisions disagree (e.g. one high-volume bin dominates), return unknown. Refute only when a qualified comparison fails both. No event exposure or complete control group is not negative evidence.

DRX uses actual monitoring/non-monitoring in qualified backlogged opportunities, the actual effective configuration and valid grant timing; not an inference from timers alone. A measurement gap requires actual serving interruption applicability, effective configuration and independently matched real gap timing, grant and delivery interruption, rather than inferring interruption from the mere configured pattern. Handover events are actual completed changes with observed packet-delivery interruption; event intervals cannot exceed the completed serving changes in the same qualified bin. The cohort and timing matches are upstream attestations, and these aggregate checks cannot prove valid raw joins or rule out unmeasured confounding. No real transfer is initiated.

### Mobility exposure and movement

Compare qualified completed serving-change frequency using ratio of sums (events per eligible observed UE-hour). Not attempts, attempts per site hour, or individual UE averages. Zero exposure is unknown.

For the ping-pong fraction, each eligible distinct completed outward A-to-B change has one normalized elapsed A-to-B-to-A return duration. A positive duration within the explicitly versioned threshold counts; a zero means explicitly observed no return through complete follow-up. It never denotes missing capture or an instantaneous event. Require sufficient full follow-up duration, unique outward-cohort lineage across all bins/windows, qualified completed changes, and count reconciliation. Durations outside observed follow-up and unresolved censored events are unknown. No definition of a universal ping-pong threshold is claimed.

Movement is measured independently, not inferred from the serving-cell identity. Speed and displacement samples must reconcile to the mobility-event cohort and fixed matched observation interval. Bound observed speed/displacement by explicit measurement uncertainties. Derive the minimum definitely-low and maximum possibly-low fractions per bin and sustained-bin bounds. Support only if the lower bound reaches the threshold and refute only if the upper bound is below it; an uncertainty interval straddling the decision stays unknown.

## Illustrative case policy

All thresholds are **synthetic fixture criteria**, not 3GPP requirements, vendor defaults or recommended operational policy. Illustrations: SINR median decline 5 dB; RSRP absolute median change limit 2 dB; neighbor absolute correlation floor 0.7; opposite-direction symbol-opportunity floor 30%; excess conditional impairment floor 25 percentage points; 60-second ping-pong return window; illustrative low-motion bounds 1.5 m/s and 15 m. Clock uncertainty criterion is an invented qualified grid tolerance for the fixture, not a synchronization standard. Real criteria require calibration against vendor/source definitions, deployment timing, numerology and measurement applicability, independently reviewed sampling and governance.

## Reproducible scenarios

| Fixture | All required predicates supported |
|---|---|
| [Interference](../examples/evidence-calculation-v031/interference.json) | Interference |
| [TDD cross-link](../examples/evidence-calculation-v031/tdd-crosslink.json) | TDD cross-link |
| [DRX latency](../examples/evidence-calculation-v031/drx-latency.json) | DRX latency |
| [Measurement gap](../examples/evidence-calculation-v031/measurement-gap.json) | Measurement gap |
| [Handover interruption](../examples/evidence-calculation-v031/handover-interruption.json) | Handover interruption |
| [Ping-pong](../examples/evidence-calculation-v031/pingpong.json) | Ping-pong |
| [Incomplete](../examples/evidence-calculation-v031/incomplete.json) | None; missing interference, synchronization and mobility sources plus unstable peer comparisons leave 12 predicates unknown |

See [each predicate's expected state](../examples/evidence-calculation-v031/expected-summary.json) and [readable generator](../scripts/build_dl_calculation_v031.py). Synthetic outcomes are engineered examples, not evidence of field diagnostic accuracy.

```sh
python scripts/build_dl_calculation_v031.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation-v031/definition.json \
  --snapshot examples/evidence-calculation-v031/interference.json \
  --overlay examples/evidence-calculation-v031/overlay.json \
  --request examples/evidence-calculation-v031/request.json \
  --pack knowledge/packs/nr-dl-throughput \
  --bindings examples/evidence-bindings/nr-dl-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
```

The report emits 106 typed results and rational calculation traces, along with review-only replay. No executable query, data acquisition, collection authorization, network action or production availability is implemented.

## Remaining DL implementation work

The eight unimplemented DL units comprise 34 predicates: transport loss and flow control, QoS AMBR and MFBR, upstream bottleneck, application-limited throughput, measurement artifact and cohort mix. These retain their logical routes. Subsequent work must qualify explicit transport/policy and measurement boundaries, including whether application-limited demand and artifact evidence can be evaluated without contradictory symptom or backlog requirements; do not simply count a logical route as implemented.
