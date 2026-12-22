# Decision-driven AIKU coverage plan

v0.19 adds the [investigation intelligence pack](../knowledge/packs/investigation-intelligence/README.md): 36 drafts across triggers, incident correlation, priority/queue limits, evidence selection, review/stops and qualified feedback; sixteen packs total 914 drafts. Ten new units have all four required predicates pinned. The [offline review planner](investigation-planning.md) demonstrates policy-scoped bounded proposals but not a real autonomous dispatcher, scheduler, data access or learning engine. The public benchmark now has 26 cases.

v0.18 adds the [site energy and investment pack](../knowledge/packs/site-energy-investment/README.md): 48 drafts across accounting, energy intensity, facilities, resource efficiency, energy-saving review and investment. Fifteen packs total 878 drafts; 12 new units have all four required predicates pinned, but live data and production readiness remain unassessed. The synthetic-only ratio calculator is separate from evidence classification. The public benchmark now contains 23 development cases.

v0.17 preserves the 830-unit corpus and adds a [versioned coverage audit](coverage-audit.md) for externally supplied qualitative register mappings and a [20-case paired development benchmark](evaluation-benchmark.md). Private operator catalog mappings stay external. Recipe metadata readiness is distinct from draft hypothesis coverage and live data readiness. Real model comparative results are not asserted; first compare independent reviewed responses in a held-out experiment.

v0.16 adds the [temporal network intelligence collection](../knowledge/packs/temporal-intelligence/README.md): 80 drafts, fourteen packs totaling 830 draft AIKUs, six temporal evidence recipes. Distinguish temporal integrity and seasonality, chronic and intermittent observed service, alarm lifecycle and service restoration, comparator validity, forecast origin and matured outcome, aggregate customer experience, and policy-scoped impact/priority uncertainty. No original catalog case-to-unit reconciliation or coverage percentage is claimed. Next: systematic coverage reconciliation, multi-domain decision evaluation and a synthetic harness benchmark of evidence sufficiency versus LLM-only retrieval.

v0.15 adds the [geospatial network intelligence collection](../knowledge/packs/geospatial-intelligence/README.md): 80 drafts, thirteen packs totaling 750 draft AIKUs, four spatial recipes. Distinguish observed coverage from unsampled zones and models, actual/candidate footprints, corridor and POI aggregates, signed prediction residuals, outage-related exposure, and uncertainty/validation. This expands the spatial decision families; no original catalog case-to-unit reconciliation or coverage percentage is claimed. Next: reconcile catalog coverage and deepen temporal/customer/business-impact intelligence and independent evaluation.

v0.14 adds the [FWA qualification and experience collection](../knowledge/packs/fwa-experience/README.md): 72 drafts, twelve packs totaling 670 draft AIKUs. Distinguish predicted candidate and actual installation/serving service, building and environmental uncertainty, radio and demand/capacity, gateway/local link, path/application and longitudinal/cohort evidence. Add three pinned evidence plans and a proposed synthetic premise fingerprint walkthrough. Next: geospatial and cross-technology/customer cohort intelligence, plus systematic coverage reconciliation and independent evaluation.

v0.13 adds the [transport and core service-path collection](../knowledge/packs/transport-core/README.md): 66 drafts, eleven packs totaling 598 draft AIKUs. Distinguish physical/timing, queue/path, GTP-U lifecycle, core/UPF forwarding, slice membership, DNS/application boundary and concurrent domain contributions. Two new evidence plans reuse versioned session-to-path, transport, service and core capabilities. FWA/customer experience is addressed in v0.14; independent coverage and field evaluation remain outstanding.

v0.12 adds the [QoS and latency collection](../knowledge/packs/qos-latency/README.md): 54 draft units, ten packs totaling 532 draft AIKUs. It adds class semantics and actual mapping, rate/admission and scheduling, flow lifecycle, scoped delay/loss and measurement investigations. The extended capability catalog adds a pinned QoS recipe while retaining prior versions. Transport and core are addressed in v0.13.

v0.11 adds the [IMS voice collection](../knowledge/packs/ims-voice/README.md): 54 draft units, nine packs totaling 478 draft AIKUs. Distinguish IMS registration and dialog, actual media resources, voice continuity and RTP/quality measurement. The [data capability metadata catalog](data-capabilities.md) introduces reusable primitive and composite contracts. Broader QoS and latency is addressed in v0.12.

v0.10 adds the [SA/NSA, multi-connectivity and CA collection](../knowledge/packs/nr-multiconnectivity/README.md): 54 draft units, bringing eight research packs to 424 draft AIKUs. Distinguish architecture, actual capability, SCG and SCell lifecycle, resource use and bearer delivery. The experimental [evidence recipe overlay](evidence-bindings.md) supports inert missing-evidence planning. VoLTE/VoNR was subsequently addressed in v0.11.

v0.9 adds the [NR HARQ, BLER and radio reliability collection](../knowledge/packs/nr-harq-reliability/README.md): 56 drafts, bringing seven public research packs to 370 draft AIKUs. The investigations distinguish first and final block outcomes, feedback loss, timing, retransmission resources, higher-layer delivery, radio-link events and cohort/model confounding. Multi-connectivity/CA was subsequently addressed by v0.10.

v0.8 adds the [NR/5GS reliability collection](../knowledge/packs/nr-reliability/README.md): 62 draft hypotheses, bringing six public research packs to 314 draft AIKUs. Diagnosis separates protocol stages, explicit rejections from missing evidence, intentional releases from unexpected service loss, and alarm lifecycle from independent service impact. Detailed HARQ/radio reliability was subsequently addressed by v0.9.

v0.7 adds the [NR capacity, congestion and scheduler collection](../knowledge/packs/nr-capacity/README.md): 48 draft hypotheses across six groups, bringing five public research packs to 252 draft AIKUs. Distinguish resource exhaustion, useful resource-time, efficiency, control/access bottlenecks, cohort distribution and eligible spare capacity. Accessibility, retainability and chronic failures were subsequently addressed by v0.8.

v0.6 adds the [NR mobility and handover collection](../knowledge/packs/nr-mobility/README.md): 60 draft hypotheses across six groups, bringing the four public research packs to 204 draft AIKUs. Distinguish reporting, preparation, execution, recovery and continuity, and abstain on incomplete failure histories. Capacity, congestion and scheduler investigations were subsequently addressed by v0.7.

v0.5 adds the [RF coverage, interference and beam management collection](../knowledge/packs/nr-rf-coverage/README.md): 62 new draft hypotheses, bringing three public research packs to 144 drafts. All remain unreviewed and unvalidated. NR mobility and handover investigations were subsequently addressed by v0.6.

v0.4 adds a second [public research collection](../knowledge/packs/nr-ul-throughput/README.md) with 48 draft uplink-throughput hypotheses. The two throughput packs contain 82 draft hypotheses (not reviewed or production validated). RF coverage has since been addressed by v0.5.

The first [public research collection](../knowledge/packs/nr-dl-throughput/README.md) implements 34 draft downlink-throughput hypotheses. This remains the proposed backlog for building 50–100 reviewed AIKUs. It is not a claim that these hypotheses or parameters have been validated. Start by asking a RAN engineer what evidence would change the decision, then acquire authorized sources and build a knowledge unit around that gap. Do not encode general textbook knowledge merely to increase the count.

| Scenario | Knowledge gap to capture | Pressure test of the model |
|---|---|---|
| Downlink throughput | Discriminate resource contention, radio quality and other limiting factors | Competing hypotheses and evidence coverage |
| Uplink throughput | Distinguish power limitation, interference and scheduler behavior | Multi-metric prerequisites and context |
| Handover failure | Release-specific control semantics and discriminating mobility failure evidence | Canonical mappings, neighbor-relation scope |
| Handover ping-pong | Context-dependent mobility trade-offs and competing objectives | Contraindications and cross-KPI effects |
| Coverage hole | Distinguish weak coverage, interference, load, and measurement sparsity | Spatial scope, measurement trust and unknowns |
| Overshooting cell | Neighbor and coverage impacts of potential controls | Multi-cell impact and spatial guardrails |
| Sector-band imbalance | Band steering, capability and capacity dependencies | Cross-carrier dependencies and traffic redistribution |
| Silent degradation | Baseline and intervention-history relationships | Temporal evidence, competing explanations |
| Intermittent accessibility | Transient and context-dependent failure behavior | Freshness and discriminating evidence |
| Cell-edge experience | Trade-offs across coverage, throughput and reliability | Multi-objective impact; operator policy remains external |

## Admission criteria for a reviewed unit

1. A concrete engineering decision, scoped to technology and release where applicable.
2. Traceable, authorized source(s) for each vendor-specific behavior or parameter mapping.
3. Canonical IDs and normalized observation definitions; label unknown or unsupported mappings.
4. Alternative explanations, evidence predicates and the conditions that reject a candidate intervention.
5. Predicted effects with uncertainty and applicability, not unsupported numerical claims.
6. Guardrails, contraindications, rollback and post-intervention validation; no live commands.
7. Independent engineering review and regression test cases for both applicable and inapplicable contexts.

## Benchmark design (next milestone)

Use identical observations, policies, tool access and candidate tasks for LLM-only, LLM+conventional documentation retrieval, and LLM+AIKU. Split by network scenario and release to avoid leakage. Hold out expert-labeled decision/evidence cases, compare hypothesis recall, evidence sufficiency, intervention suitability, unsafe recommendation rate, reproducibility, tokens and latency. A synthetic conformance fixture is not proof of field accuracy. Record uncertainty and abstention, and separate diagnostic retrieval quality from end-to-end decision quality.
