# v0.37 — complete NR UL throughput evidence route implementation

The 0.10.0 UL calculation definition version adds the final 46 routes and 24 identities to the previous 157 routes. It retains all prior calculator pins, criteria and exact contracts. No knowledge unit, policy, intervention, catalog or vendor route was changed.

| UL hypothesis | Evidence 1 | Evidence 2 |
|---|---|---|
| Logical-channel priority | Independent actual affected-channel backlog and allocation partition | Observed policy-consistent deferral in actual eligible competing-channel state with exact effective policy identity |
| RLC retransmission | Increase in actual AM retransmitted byte share, excluding HARQ | Increased RLC overhead and reduced distinct delivered payload per eligible allocated resource |
| RLC reassembly | Resolved missing/incomplete segment share at receiving RLC | Adverse actual gap-conditioned delivery/expiry delay versus matched control reassembly groups |
| PDCP reordering | Resolved earlier sequence gaps with later arrival | Actual gap-conditioned delivery/wait delay versus matched no-gap controls |
| PDCP discard | Increase in actual sending-side age-associated discard share | Qualified pre-discard age versus retained SDUs and actual applicable configured limit |
| Transport loss | Normal observed distinct radio-exit delivery despite impaired end-to-end delivery | Independently reconciled post-radio distinct packet loss increase on exact actual path |
| Downstream bottleneck | Actual arrival/departure/queue/discard conservation plus accumulating backlog or pacing | Independently matched radio exit and receiving application delivery-rate disparity |
| QoS AMBR | Actual authorized applicable aggregate UL rule and observed limiting exposure | Sufficient actual offered traffic with admitted aggregate throughput near the effective limit |
| QoS MFBR | Actual authorized applicable GBR flow rule and observed limiting exposure | Sufficient offered traffic with identified GBR flow rate near the effective limit |
| Application limited | Independently corroborated insufficient offered new-data rate and actual low new-byte backlog | Matched pre-existing authorized active-transfer rate remains normal, plus common PRB-headroom evidence |
| Measurement artifact | Documented reported byte, duration, direction, aggregation or filter semantics shift | Independent validated same-boundary recomputation remains stable despite apparent reported loss |
| Cohort mix | Change in fixed disjoint comparable-cohort exposure weights | Within-cohort rates stable and baseline rates reweighted to current exposure explain observed aggregate loss |

## Qualification and interpretation

The engine consumes independently qualified, matched and complete synthetic records. Group-specific observation context, unique phase/bin lineage, source quality, supported typed units, scope and denominators are checked. Missing observations and contradictory partitions, applicability, paths or identities remain unknown. Normal resolved observations can refute predicates. Shared symptom, actual queue, demand and resource predicates retain existing calculation pins. Actual raw sequence-number wrap, duplicate elimination, RLC segmentation, PDCP timer decoding, QoS class mapping, selection of matched samples, topology and flow correlation, and actual scheduler-policy decoding are upstream requirements, not algorithms implemented by this release.

RLC AM transmitted bytes are not MAC HARQ attempts or distinct upper-layer delivered bytes. The RLC payload-efficiency comparison reconciles retransmission accounting with the separate RLC share observation and independently reconciled resource and distinct useful delivery denominators; it does not estimate causal impact of disabling retransmission. Receiving gap comparisons use independently observed resolved delivery-or-expiry delays in matched gap and no-gap groups; they are not estimates from missing timestamps. PDCP age-discard observations are conditioned on known applicable age-limit configuration and actual resolved sender-side disposition. Unsupported or unavailable configurations must be represented as unknown rather than inferred from missing records.

The logical-channel policy comparison requires independently qualified actual prioritization/restriction applicability, affected traffic backlog and policy-consistent deferral outcome; it does not reconstruct actual scheduling decisions from configuration alone. Policy limits must match exact direction, applicable class, aggregate or flow identity and independently observed offered/admitted bytes and exposure. An installed rule alone does not prove enforcement. The AMBR and MFBR records maintain consistent effective metadata between enforcement and plateau observations. Synthetic class tokens are normalized abstractions, not a release-specific policy decoder.

Radio exit and receiving application delivery are different accounting boundaries. Loss uses independently reconciled confirmed distinct packet loss, not unobserved packets. Queue growth uses byte conservation with actual arrivals, departures, confirmed discards and queue state; queueing or pacing accompanies the observed deficit but does not prescribe an action. Distinct boundary byte counts must be normalized to the same useful payload semantics: encapsulation, duplicates, buffering, in-flight traffic and complete follow-up are upstream. The downstream comparison reconciles end-to-end delivered bytes with the scoped measured rate.

Application limitation needs independently corroborated offered bytes, eligible observation duration and actual low backlog, not a low achieved rate alone. An already-authorized controlled observation is explicitly disjoint from the ordinary observation; the calculator starts no test transfer. For measurement artifacts the apparent numeric throughput comparison has matching declared payload/time definitions while independently documented underlying filter semantics differ in the synthetic scenario. If the common symptom itself sees incompatible payload/time definitions, it remains unknown; do not force full support. Truly independent recomputation must have distinct lineage and stable exact definition. It is not a correction inferred from changed metadata by itself.

The cohort calculation checks fixed ordered disjoint definitions and independently reconciled actual exposure and distinct byte partitions. Aggregate rate is the exposure-weighted mean of actual rates, then the baseline within-cohort rates are reweighted by the current exposure. Both within-cohort stability and observed aggregate decline explained within tolerance are required. This is descriptive composition accounting, not a causal counterfactual or proof of cohort comparability; actual selection and calibration remain upstream.

## Synthetic fixtures and coverage

New illustrative criteria in the [definition](../examples/evidence-calculation-v037/definition.json) are 30% adverse share, 20 percentage-point excess, 25% rate deficit, 10% rate stability, 90% actual radio delivery share and 20 ms matched delay excess. They are not standardized trigger thresholds, timers or production policy. Every example is invented. The twelve impaired cases each fully support only their named hypothesis; normal and incomplete cases support no full hypothesis. The incomplete case omits RLC, PDCP, flow, QoS, measurement and transport records and yields 19 unknown predicates. See the [expected states](../examples/evidence-calculation-v037/expected-summary.json).

| Scope | Required routes implemented | Full units | Calculators |
|---|---:|---:|---:|
| NR UL throughput | 203/203 | 48/48 | 105 |
| NR DL throughput | 140/140 | 34/34 | 74 |
| Combined across entire corpus | 343/3,671 (9.3%) | 82/914 (9.0%) | 179 |

The UL definition uses 26 logical source families, not 26 real data systems. Complete route coverage is not a validation of diagnostic accuracy or real-network automation. The other corpus domains remain substantial work.

```sh
python scripts/build_ul_calculation_v037.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v037/definition.json \
 --snapshot examples/evidence-calculation-v037/cohort-mix.json \
 --overlay examples/evidence-calculation-v037/overlay.json \
 --request examples/evidence-calculation-v037/request.json \
 --pack knowledge/packs/nr-ul-throughput \
 --bindings examples/evidence-bindings/nr-ul-throughput-v023-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.9.yaml
```

The output is a 203-trace synthetic calculation and review-only replay. Collection authorization and execution authorization are false. Production counter mapping and approved thresholds, data-source connector binding, qualified actual observations, pilot validation and operator authorization are all separate stages.
