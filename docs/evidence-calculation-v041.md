# v0.41 — NR capacity service, demand and accessibility

Capacity family definition 0.14.0 adds 36 exact required evidence routes across nine existing capacity hypotheses and 27 distinct calculator identities. All 124 prior targets and criteria remain unchanged, including reuse of the resource-efficiency discrepancy symptom for the new hypotheses. No changes to the capacity knowledge pack, predicate wording, bindings or capability catalog are required.

| Hypothesis | Observation | Corroboration and discriminator |
|---|---|---|
| GBR shortfall | Active actual eligible GBR scopes with adequate offered workload deliver below the applicable objective | Compare actual rate objectives over matched eligible exposure and radio pressure; exclude insufficient demand, wrong policy and upstream limitation |
| QoS contention | Shared constrained radio resources accompany concentrated service deficits in one actual concurrent class | Reconcile class queue conservation, effective priority, demand exposure, allocation and distinct delivery; bound admission, policing and applicable rate ceilings |
| AMBR mix | Backlogged actual aggregate policy scopes plateau near independently qualified ceilings despite usable headroom | Exact independently reconciled applicable ceiling and active exposure, with wrong scope, application and resource limitation checks |
| Application demand | Useful traffic falls with low allocation despite comparable actual radio availability | Distinct available offered workload falls, backlog remains low and actual boundary queue conserves without discard/accumulation; exclude rate, feed and access limitations |
| DL buffer starvation | Demand-present sampling opportunities have verified empty target DL scheduling buffers | Conserve distinct upstream and target-buffer workloads; localize shortage before scheduler rather than infer from utilization; exclude application, policy and observability alternatives |
| Transport feed | Backlogged demand exceeds delivered service with actual radio headroom and verified non-radio boundary impairment | Independently reconcile distinct upstream queue/loss/egress accounting; check policy, application and measurement-layer alternatives |
| Carrier unavailability | Verified usable directional resource exposure falls, while surviving resource utilization rises | Reconcile configured/available/unavailable exposure and affected cohort migration; distinguish energy-saving with no unmet demand and unsupported combinations |
| Band eligibility | Backlogged retained source-layer cohort despite usable alternate-layer headroom | Join ordered actual device, configuration, target RF and topology eligibility observations for the same qualified population, rather than multiply independent marginal eligibility rates; check active alternate resources and sustained demand |
| Small-cell offload | Loaded macro and overlapping candidate small-cell opportunities with actual headroom | Reconcile verified eligible transition outcomes and retained unmet service on the macro; distinguish different service areas, unsuitable target coverage and transient demand |

## Qualification

The implementation consumes invented, independently qualified observations only. A source contract, exact measurement scope, direction, group-specific context and per-bin lineage must agree. Unknown is not false: a missing observation, unresolved partition, incompatible identity, zero denominator, missing applicable objective or contradicted normalized ledger yields unknown. DL buffer starvation is direction-inapplicable for UL and remains unknown there. The shared resource-efficiency anomaly compares observed resource/service expectation discrepancies against the matched reference; it is not a declaration of a network fault.

The individual GBR and aggregate rate-policy calculations use ordered actual eligible scopes, each effective configured bit/s objective multiplied by qualified exposure seconds, divided by eight for the byte denominator. A GBR target is not a maximum rate; AMBR is evaluated only at its independently established effective aggregate policy boundary, not applied per arbitrary individual flow. Per-scope demand includes eligible opening backlog and newly available bytes without double counting. Near-ceiling evidence is descriptive, not proof of a policing mechanism; the illustrative tolerance is inherited from the synthetic comparison criteria. Exact policy applicability, rate definition, aggregation scope, and measurement period are upstream qualifications.

The QoS contention model compares two explicitly matched simultaneous classes within the same shared scheduler scope. Actual applicable service objectives and actual effective relative priority must be independently established; priority or bandwidth entitlement is never derived from a 5QI label. Offered available workload includes opening queue contents. Distinct delivery, discarded and closing bytes must conserve that offered total, with actual queue pressure and allocation differences checked independently. These calculations do not infer a scheduler algorithm or a fair allocation policy.

Non-radio boundary accounting enforces opening + arriving = transferred + discarded + closing, with unresolved bytes zero. Distinct user/service demand may be present even when the target DL scheduling buffer is empty; the two-stage model requires conservation at both boundaries and growth before the scheduler. Transport-feed corroboration is limited to actual independently reconciled queue/loss/egress evidence (including explicit independently qualified impairment); it does not infer one-way delay from unsynchronized clocks or identify a proprietary bottleneck from absent observations. A delay-only impairment without a qualified queue/loss/egress shortfall is not sufficient for this calculator.

Carrier availability is a directional resource-exposure ledger, not nominal bandwidth or cell count. Configured exposure must remain comparable in current/reference bins, available plus unavailable must conserve it, and surviving-resource utilization uses the surviving available denominator. Observed affected-cohort migration is independently qualified; no UE migration sequence or transfer is simulated.

Band eligibility uses a complete, ordered, binary, independently qualified per-request vector for each constraint with the same cohort identity and length. Joint eligibility is the intersection across device/combination, effective configuration, actual target RF and topology, with ineligible share computed from the complement. Missing and unresolved outcomes must not be encoded as false. The small-cell comparison is qualified on actual overlapping service opportunities and a separately verified feasible transition cohort; it is not a recommendation to force transfer. Actual geo/coverage selection and relationship validity remain upstream.

All criteria are unchanged invented thresholds. The normative standards/vendor interpretation, real source normalization, policy ownership, operator approval, feature applicability and field validation remain outside this reference implementation. No network collection, service-policy change, carrier control, steering or execution is authorized.

## Coverage

| Scope | Implemented required routes | Fully implemented units | Calculator identities |
|---|---:|---:|---:|
| NR DL throughput | 140/140 | 34/34 | 74 |
| NR UL throughput | 203/203 | 48/48 | 105 |
| NR capacity | 160/192 (83.3%) | 40/48 | 123 |
| Corpus | 503/3,671 (13.7%) | 122/914 (13.3%) | 302 |

33 logical synthetic source families are used by the capacity calculation definition. The [14 synthetic scenarios](../examples/evidence-calculation-v041/expected-summary.json) cover nine new cases, two historical cases, normal DL/UL and incomplete observations. Exact previous pins and standalone replay, qualification and arithmetic boundary cases are tested. Implementation coverage is not field-confirmed diagnostic accuracy.

```sh
python scripts/build_capacity_calculation_v041.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v041/definition.json \
 --snapshot examples/evidence-calculation-v041/transport-feed.json \
 --overlay examples/evidence-calculation-v041/overlay.json \
 --request examples/evidence-calculation-v041/request-ul.json \
 --pack knowledge/packs/nr-capacity \
 --bindings examples/evidence-bindings/nr-capacity-v024-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.10.yaml
```

The report returns 160 exact predicate traces and review-only assessment; collection and execution authorization remain false.
