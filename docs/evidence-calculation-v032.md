# v0.32 — Complete deterministic NR downlink predicate coverage

This release adds **34 exact predicate routes and 17 operations**. All **140/140 required predicates across 34/34 units** in the existing NR DL throughput pack now have a deterministic calculator. There are 74 versioned allowlisted operations using 23 normalized source families (adds application, transport and measurement to the previous 20). Across the unchanged corpus, 140/3,671 predicates (3.8%) now have implemented calculations, separate from the existing 3,671 logical routes across 914 units.

The [v0.32 definition](../examples/evidence-calculation-v032/definition.json) is version 0.5.0, retaining all 106 earlier target pins, versions and criteria. The new snapshot schema expands only the per-bin field bound from 64 to 96; exact typed field allowlists, source and scope checks and historical snapshot schemas are retained. No public knowledge-unit predicate, unit revision, catalog or historical binding was silently changed. The calculation factory accepts all five exact historical definition families.

**Implementation coverage is not diagnostic completeness or production readiness.** In particular, one existing artifact hypothesis retains a genuine-degradation symptom that is not established when the reported KPI has incompatible semantics. See the explicit limitation below. All source fields and criteria are invented synthetic contracts, not native vendor counters or operator policy.

## Final eight units

| Unit | New calculations |
|---|---|
| Transport loss | `nru_sequence_loss`: confirmed distinct sent/received NR-U sequence outcomes, matched-reference loss increase. `transport_loss_high`: independently reconciled actual transport packet loss, separate from NR-U sequence accounting. |
| Transport flow control | `nru_feedback_rate_low`: actual valid normalized requested delivery rate below independently expected backlogged rate. `du_buffer_underfed`: simultaneous DU underfeed and eligible unused radio resources during qualified upstream backlog. |
| QoS AMBR | `qos_rate_cap_active`: authorized effective session/UE-AMBR rule, actual rule engagement, adequate offered rate and observed admission plateau. `non_gbr_flow`: actual non-GBR membership in applicable session/UE scope. |
| QoS MFBR | `gbr_mfbr_active`: effective authorized flow-MFBR, actual engagement, adequate offered rate and measured admission plateau. `gbr_flow`: confirmed GBR flow membership in applicable provisioned rule. |
| Upstream bottleneck | `upstream_arrivals_low`: aligned sender-to-RAN ingress unique payload deficit under independently observed sustained demand. `upstream_path_impairment`: independent nonradio path delay median or confirmed packet-loss increase. |
| Application-limited | `offered_load_low`: ordinary offered rate decline and little ordinary backlog. `controlled_transfer_normal`: already recorded, authorized, disjoint matched controlled-transfer rate does not decline materially. `application_prb_headroom`: actual unused eligible air resources during the separate backlogged controlled-transfer observation. |
| Measurement artifact | `counter_definition_changed`: complete reported KPI metadata confirms definition drift. `independent_kpi_normal`: independently matched measurement with unchanged semantics does not reproduce the apparent reported decline. |
| Cohort mix | `cohort_mix_changed`: total variation in disjoint exhaustive cohort active-time mixture weights. `within_cohort_stable`: qualified rates within each invariant cohort remain stable; output includes mix-only counterfactual and within-rate residual. |

Every new unit also routes its exact common goodput symptom; appropriate routes reuse the prior demand and PRB-headroom operations. The application-specific headroom calculator retains the same output metric and exact prior logical source pair, but explicitly measures the controlled-transfer exposure instead of reusing ordinary backlogged time. This is a new calculator identity, not an alteration of the historical headroom operation.

## Arithmetic and qualification

### NR-U, transport and flow control

Loss requires a distinct eligible sent population, independently confirmed delivered and lost outcomes, and complete resolution of pending/censored outcomes: sent = received + confirmed lost. The unresolved population must be zero after qualified follow-up. Sequence reset/wrap, reorder, packet mapping and duplication must be resolved upstream. A missing observation is not a loss. NR-U sequence and transport packet counts are separate populations and denominators, not interchangeable. Transport additionally cross-reconciles independent packet counts against the same effective path and observation scope. The illustrative loss decision requires both material current loss and an increase against matched baseline; disagreement returns unknown.

Feedback uses an independently qualified actual requested rate in bit/s, not buffer-size bytes converted to a rate without measured time. Expected requested rate must be independently established for sustained eligible backlog and the same boundary. Compare actual/expected deficit per bin and require sustained evidence. For DU underfeed, require qualified upstream backlog time, actual DU low-buffer time and the intersection with eligible unused-air-resource time. Check independently reconciled eligible exposure, bounded subset accounting and actual available/allocated PRB-symbols. Separate underfeed and headroom aggregates alone are not sufficient to prove their simultaneous occurrence; the intersection must already be qualified.

### Policy / enforcement

The rule identity, kind, authorization, actual effective state, direction, traffic membership and enforcement accounting boundary must be scoped and independently qualified. Session/UE-AMBR applies to the selected non-GBR aggregate scope; the calculator does not compare an arbitrary single service's goodput to an aggregate cap. Flow-MFBR is scoped to the actual applicable GBR flow. No policy rule is inferred from throughput.

For each bin, reconcile offered/admitted bytes and exposure against independent measured admission, actual limiting duration and rule identity. Require positive sufficiently observed exposure. All three conditions must hold: offered rate exceeds the cap by the configured margin, admitted rate is within a declared tolerance of the cap, and independently observed rule-limited exposure reaches a declared fraction. Rule absence, inactive state or known different applicable rule type does not support the requested cap. An unauthorized or internally inconsistent effective rule is unknown. A merely similar measured rate with zero observed rule engagement is not a supported cap predicate. The rule's payload/accounting boundary must be normalized, not assumed equal to application or radio goodput. No provisioned rule is created, changed or enforced.

### Upstream and application boundaries

Upstream compares unique payload offered by an already authorized recorded controlled sender against ingress on the independently resolved aligned nonradio path. Demand and sender observations must agree; received bytes cannot exceed the scoped distinct offered cohort. Arrival deficit is not synonymous with packet loss. Independently qualified path delay (same measured timing definition and clock context) or confirmed distinct packet loss may demonstrate upstream degradation. Missing or incomplete observations leave the affected comparison unknown. Neither operation launches a probe.

For application-limited traffic, ordinary payload/time and backlog describe the original affected comparison, not the separate controlled transfer. A separately recorded authorized control must be independently matched for RF, path and UE/cohort, with complete observed useful bytes/time and an approved comparable baseline. Both normal controlled-transfer throughput and controlled-transfer PRB headroom join to the same exact context/lineage in the shared comparison source. Ordinary and controlled lineage must be distinct; the existing ordinary PRB-headroom operator still requires actual ordinary backlog. This retains the original requirement of a backlogged interval without falsely interpreting ordinary application-idle PRBs as an independently probed radio opportunity. Actual disjointness, authorization, and matched RF/path are upstream qualifications, not claims independently proven by aggregate tokens.

### Measurement artifacts — explicit historical hypothesis limitation

The existing `nr.dl.measurement-artifact/symptom` predicate asks to verify *real* lower throughput in the matched cohort using the shared `dl_throughput_below_baseline` calculator. The existing exact predicate is intentionally preserved to avoid changing old pack revisions, semantic pins and requests.

The fixture illustrates apparent reported 80 to 40 Mbit/s under changed measurement denominator semantics, while the independent same-intended-cohort measurement remains 80 to 80 Mbit/s:

- `counter_definition_changed`: **supported**; compared metadata records identify the changed denominator definition.
- `independent_kpi_normal`: **supported**; the apparent numeric reported decrease does not reproduce with the independently qualified same-semantics method.
- Existing genuine-degradation symptom: **unknown**, because the reported numerator/time semantics cannot be validly compared as real like-for-like goodput.

The replay correctly does **not** mark the whole hypothesis fully supported. All three predicates have executable operators; the limitation is the original hypothesis's genuine-symptom gate, not missing calculation coverage. Do not turn an incomparable KPI into a true real-degradation flag merely to obtain complete support. An independently established invariant measurement can later refute or support a genuine decline through a separately qualified same-semantics observation. A future explicitly versioned knowledge-contract revision should distinguish reported complaint from verified real degradation for measurement-artifact cases. All actual changes affecting eligibility, payload inclusion or time denominator must be reflected in the normalized rate-definition tokens; filter/aggregation/reset metadata are independently compared, not used to silently rewrite them.

### Composition / Simpson's paradox

Use fixed ordered disjoint, exhaustive invariant strata, with matched capability, service, radio-quality and demand definitions. Independent cohort exposure must equal measured cohort active time; totals of bytes, seconds and samples must exactly reconcile to the aggregate numerator, denominator and support count. Require positive exposure and minimum samples for *every* included stratum in every bin, including baseline. Missing or newly absent cohorts do not count as zero stable rates. The ordered identity vector and independence of samples are upstream qualifications.

For cohort i and phase p, rate r(i,p) is 8 × summed distinct bytes / summed eligible seconds / 1,000,000; weight w(i,p) is cohort eligible seconds / total eligible seconds. Compute mixture total variation = 1/2 × sum of absolute current-to-reference weight differences. For stable within-cohort rates compare every cohort rate with the same-stratum positive baseline rate; the mix-only counterfactual is sum of current weights × baseline stratum rates. Output actual aggregate drop, mix-only drop and residual (actual drop minus mix-only drop). This is a standardized descriptive decomposition, not a causal counterfactual prediction.

Fixture: cohort rates stay 20 and 100 Mbit/s. Active-time weights change from 20%/80% to 80%/20%; aggregate decreases from 84 to 36 Mbit/s, and the mix-only counterfactual is exactly 36. A genuine aggregate reduction therefore does not imply within-cohort degradation.

## Test criteria and scenarios

Example criteria (not recommended real limits): 8% material loss and 5 percentage-point increase, 25% requested-rate deficit, 60% simultaneous underfeed/headroom fraction, 25% excess offered rate over policy cap, 10% plateau tolerance, 70% observed engagement, 25% upstream arrival deficit, 10 ms path-delay increase, 25% ordinary offered-rate decline, 10% controlled-transfer decline tolerance, 25% total-variation mix shift, 10% within-cohort stability. All are versioned in the definition and require operator calibration and review before real use.

| Synthetic fixture | Whole hypothesis fully supported |
|---|---|
| [Transport loss](../examples/evidence-calculation-v032/transport-loss.json) | Transport loss |
| [Transport flow control](../examples/evidence-calculation-v032/transport-flow-control.json) | Transport flow control |
| [AMBR](../examples/evidence-calculation-v032/qos-ambr.json) | QoS AMBR |
| [MFBR](../examples/evidence-calculation-v032/qos-mfbr.json) | QoS MFBR |
| [Upstream](../examples/evidence-calculation-v032/upstream-bottleneck.json) | Upstream bottleneck |
| [Application-limited](../examples/evidence-calculation-v032/application-limited.json) | Application-limited |
| [Measurement artifact](../examples/evidence-calculation-v032/measurement-artifact.json) | None; artifact-specific predicates supported, original real-degradation symptom unknown |
| [Cohort mix](../examples/evidence-calculation-v032/cohort-mix.json) | Cohort mix |
| [Incomplete](../examples/evidence-calculation-v032/incomplete.json) | None; missing transport, measurement and application evidence plus unmatched peers leave nine predicates unknown |

See [expected predicate states](../examples/evidence-calculation-v032/expected-summary.json) and the [readable fixture builder](../scripts/build_dl_calculation_v032.py). No synthetic scenario establishes unique causation or diagnostic accuracy in real networks.

```sh
python scripts/build_dl_calculation_v032.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation-v032/definition.json \
  --snapshot examples/evidence-calculation-v032/cohort-mix.json \
  --overlay examples/evidence-calculation-v032/overlay.json \
  --request examples/evidence-calculation-v032/request.json \
  --pack knowledge/packs/nr-dl-throughput \
  --bindings examples/evidence-bindings/nr-dl-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
```

The existing report has 140 exact typed predicate results and rational traces with review-only replay. Historical v0.28–v0.31 fixtures and operations are preserved. There is no query execution, raw telemetry parser, native counter mapping, field calibration, collection authorization or network operation.

## Next phase

Move to the NR uplink throughput pack with independently qualified uplink direction, UE power, PUSCH/PUCCH, grants, buffer status, path, HARQ and device limitations. Reuse only direction-independent operations where exact logical source, predicate, units and scope contracts permit. Do not reuse DL variants under a different direction by replacing labels alone.
