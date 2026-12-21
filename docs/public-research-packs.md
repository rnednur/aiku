# Public research knowledge packs — draft 0.3

## Why this profile exists

An independent AIKU project cannot assume access to proprietary radio software parameters, field experiments, or private operations manuals. A public research pack captures **structured engineering hypotheses anchored to public protocol mechanisms**. It addresses what evidence an agent should obtain and how to discriminate explanations rather than copying general textbook descriptions. It is useful for investigation and benchmarking, but cannot confer operational authority or establish a tested vendor intervention. A standard defining a procedure is not proof that a particular network is impaired by it.

This release adds a separate v0.3 `public_research` manifest and unit schema. Original v0.1 equipment-specific packs and the v0.2 synthetic catalog stay supported. Public units are necessarily `draft` and cannot be promoted to reviewed in this profile. Standard version citations are reference editions, not a claim of feature support on all releases. Compatibility uses the explicitly named technology; further vendor/product/software selectors may constrain a pack if documented. Absence of a vendor selector is not validation for every vendor or software release. Each unit includes free-text applicability conditions that are NOT automatically evaluated. The v0.2 catalog overlay does not yet consume this profile; the new manifest embeds a normalized metric and source registry.

## Evidence contract

A research observation flag is not a vendor-provided counter or automatically calculated KPI. It is a normalized predicate requested of an authorized evidence connector or human reviewer:

- `1`: the documented proposition is supported by appropriate telemetry, matched comparison, and source trace.
- `0`: the proposition is explicitly refuted by appropriate telemetry.
- Omitted: evidence unavailable, stale, untrusted, ambiguous, unsupported, or not applicable. It evaluates as unknown, never false.

Each flag has a definition in the manifest. The operator must establish baseline, scope, timestamps, consistent denominators, and acceptable threshold/aggregation window before deriving it. For traceability the observation carries a source and observation time. The one-hour `max_age_seconds` used in this draft is a provisional demonstration freshness budget for derived evidence, **not a standard-prescribed monitoring interval** and not a validated production policy. Underlying observation windows and recency must be evaluated locally. Many cases require detailed UE or protocol observability (e.g., CSI aging, HARQ feedback, PDCP sequence gaps). If the operator cannot access those measurements, AIKU must abstain or look for an independently validated evidence proxy; it must not invent measurements or infer them from a superficially related cell KPI.

The generic symptom metric is designated in the pack. Retrieval ranks candidates using the weighted fingerprint and requires at least one matched non-generic predicate in this profile. A symptom-only observation returns no candidates rather than a large list of tied generic matches. Matches are not probabilities or causal proof; assessment still evaluates required evidence. A failed predicate can weaken a hypothesis; unknown means more evidence is required.

## Provenance and safety

Each unit references one or more exact public standards editions in the manifest. The public-standard source supports a mechanism or measurement concept. The **engineering inference, evidence conjunction, and diagnostic suggestion are authored hypotheses and not standardized troubleshooting rules**. No confidence probability is fabricated. All predicted intervention effects are empty. Parameter references, where present, denote public protocol configuration concepts, not vendor CLI names, safe ranges, mappings, defaults or write values.

All interventions describe read-only investigations for synthetic or authorized evidence, with explicit prerequisites, contraindication and guardrail. They cannot become review-eligible because the unit must remain draft. The read-only assessment engine remains synthetic-observation mode only. No live network connectivity, execution or automated tuning is implemented. Real vendor-specific intervention packs will require independently verified sources, engineering review and a separate approval lifecycle.

## Quick start

```sh
aiku validate knowledge/packs/nr-dl-throughput
aiku search knowledge/packs/nr-dl-throughput --observation knowledge/packs/nr-dl-throughput/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-dl-throughput --observation knowledge/packs/nr-dl-throughput/example-observation.yaml --unit nr.dl.interference
```

The example observation is synthetic and intentionally favors the interference hypothesis. Even if all evidence and gates are true, assessment returns blocked because the unit is draft. Actual measurements may be absent and the hypothesis may be wrong. These fixtures test contract behavior, not network diagnosis accuracy.

See the [collection index](../knowledge/packs/nr-dl-throughput/README.md). Documentation and examples are paraphrased; linked standards remain copyrighted by their respective holders. No source files or proprietary counter definitions are redistributed. Project licensing remains undecided.

## v0.4 uplink expansion

The [uplink collection](../knowledge/packs/nr-ul-throughput/README.md) uses the same schema version 0.3 with pack revision 0.4.0. Its 48 hypotheses use a separate directional metric registry, with shared research controls. A PHR is not automatically proof of UE power saturation, DL CQI or RSRP is not a measurement of gNB PUSCH receive quality, and UL HARQ retransmissions are distinct from configured PUSCH repetitions. PDCCH, SR, BSR, actual grants and UE queues require matched directional evidence. Source editions are mechanism references, not release compatibility guarantees.

```sh
aiku validate knowledge/packs/nr-ul-throughput
aiku search knowledge/packs/nr-ul-throughput --observation knowledge/packs/nr-ul-throughput/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-ul-throughput --observation knowledge/packs/nr-ul-throughput/example-observation.yaml --unit nr.ul.power-limited
```

The power-limited fixture and five additional synthetic fixtures test fingerprint retrieval, required evidence and draft intervention blocking across several competing domains. They are not field accuracy benchmarks. Directed alternatives refer to units within each pack; cross-pack graph resolution and global normalized metric migration are future work.

## v0.5 RF expansion

The [RF collection](../knowledge/packs/nr-rf-coverage/README.md) continues to use the v0.3 schema. It includes propagation, interference, antenna/asset, identity, beam and spatial/measurement hypotheses. TR 38.901 is a non-normative channel-model study and ITU-R P.2109 is a statistical building-entry-loss recommendation: neither is a site-calibrated propagation model. Laboratory RF requirements are not deployed fault diagnostics. The existing public-standard provenance field covers public technical references, with their limitations explicit in each source scope.

Each RF fingerprint includes a generic observed discrepancy and two case-specific composite evidence requests. A separate required discriminator tests competing explanations. A map or model residual alone does not establish a network fault, missing observations never prove a dead zone, PCI is not a global identity, SSB and CSI-RS resources are not interchangeable, and DL reference measurements do not establish UL receiver conditions. A positive composite flag must be justified by appropriately matched, independently corroborated observations. The engine does not derive those flags from raw observations or assess free-text applicability. Shared cross-pack raw metric normalization, spatial computations and independent field evaluation remain future work.

```sh
aiku validate knowledge/packs/nr-rf-coverage
aiku search knowledge/packs/nr-rf-coverage --observation knowledge/packs/nr-rf-coverage/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-rf-coverage --observation knowledge/packs/nr-rf-coverage/example-observation.yaml --unit nr.rf.overshoot
```

Seven synthetic fixtures test conformance only. All investigated actions are read-only and draft status blocks even fully supported synthetic assessments.

## v0.6 mobility expansion

The NR mobility pack maintains the same schema and evidence/assessment contract. Connected
handover, idle/inactive reselection, inter-system procedures, conditional handover and
MR-DC secondary-leg changes are scoped separately. Normalize full source/target/recovery
identities, time alignment, actual procedure stages and eligible attempt denominators
before deriving a case flag. A UE-specific procedure trace may be unavailable to an
operator; absence of a collected event does not establish nonoccurrence. Neither a
handover success counter nor a short target dwell proves continuous service or an MRO
failure class. The pack does not implement trace parsing, procedural classification, or
automatic parameter optimization. Synthetic fixtures only establish conformance.

## v0.7 capacity expansion

The NR capacity pack adds aggregate service-pressure and resource-accounting investigations
without changing the profile. Utilization requires actual direction and available
resource-time; active backlog and service shortfall distinguish saturation from busy but
healthy operation. PRB headroom may not be accessible to a given demand cohort. Compare
new delivered payload, HARQ/RLC repeats, control and access opportunity, actual carrier and
QoS eligibility, and non-radio constraints without summing overlapping measurements.
Counter semantics, allocation mechanisms, thresholds and temporal models require local
validation. No automatic capacity estimate, vendor scheduling rule or optimization action
is implemented.

## v0.8 reliability expansion

NR/5GS accessibility, retainability and chronic fault investigations keep the existing
research evidence and review contract. Distinguish intended access restrictions, initiated
attempts, explicit failures, valid fallback, RRC and NAS procedure stages, session/flow
resource outcomes and verified service continuity. An alarm state or RRC context release
does not establish a customer-impacting failure. Align independent service observations
with verified state, topology and episode evidence; distinguish truly absent evidence from
collection gaps, duplicates and lifecycle updates. Authentication and security investigations
use only approved non-secret outcome metadata, never keys or subscriber identifiers.
The pack does not implement a trace parser, live fault correlation, automated causality or
configuration tuning. LTE-specific, IMS and general transport/core investigations remain
separate future knowledge domains.

## v0.9 HARQ and radio reliability expansion

The NR HARQ collection retains schema 0.3 and the read-only, draft intervention contract.
Track block identity with actual process, direction, serving cell, codeword, NDI, grant and
lifecycle context. Distinguish known first-decode results, feedback ambiguity, repeat
resource-time, unresolved delivery, and censored histories. Actual eligible feedback timing
and codebook interpretation depend on configuration and procedures. Compare matched RF,
format, rank, size, QoS and device strata. MAC and RLC recovery counts may overlap; PDCP
reordering and intentional duplication are distinct. Model residuals and mobility or
radio-link event associations are not causal proof. Composite flags require independently
corroborated evidence and approved scope, not an assumption from an aggregate KPI. No
automated trace reconstruction, universal BLER target, production estimator, or safe
parameter optimizer is implemented. Seventeen synthetic fixtures exercise conformance.

## v0.10 multi-connectivity and carrier aggregation expansion

NR SA and MR-DC/CA investigations maintain schema 0.3. Actual architecture and
master/secondary roles, applicable X2/Xn procedure, feature and capability
combination, eligible scope and direction must be established independently.
Distinguish candidate, configuration, preparation, activation/dormancy, eligible
resource opportunity, actual scheduling and unique delivery. Do not equate
SCG and SCell state, or mode indicator and actual payload carriage. The existing
NR technology selector does not compute deployment mode or enforce free-text
applicability. Source editions are mechanism references only. Nineteen synthetic
fixtures exercise conformance, not field accuracy. The separate
[evidence-binding overlay](evidence-bindings.md) is planning-only; no data
source or recipe is invoked.

## v0.11 IMS voice expansion

Scope actual LTE/EPS VoLTE, NR/5GS VoNR and shared IMS/media procedures.
Distinguish access/IMS registration, initial and final SIP outcomes, expected
media direction, dedicated EPS bearer versus 5GS QoS flow/radio mapping,
unique voice delivery, late discard, codec state, mobility and independently
measured service continuity. EPS fallback for establishment and SRVCC for an
established call are different and require verified feature applicability.
Estimated quality is model-dependent and not listening evidence. Metadata only:
no audio, payload, subscriber identifiers, raw signaling or credentials. The
19 synthetic examples establish conformance only. Existing technology selectors
do not infer IMS deployment or validate free-text conditions. The separate
[data capability metadata catalog](data-capabilities.md) only adds planning-time
referential checks.


## v0.12 QoS and latency expansion

Scope the actual LTE/EPS and NR/5GS architecture, QCI/5QI namespace and effective
profile. Distinguish local 5QI characteristics from numeric labels, session-scoped
QFI and flow-to-radio-bearer mapping. Compare actual eligible demand and applicable
rate/averaging/burst conditions; admission priority is not scheduling priority.
PDB scope and applicable resource type matter; radio-only delay, RTT and
end-to-end application latency are not interchangeable. Use qualified direction,
endpoints, clock quality, exposure and sample accounting; separate late, lost,
duplicate and unresolved delivery. The 54 draft mechanisms and 19 synthetic
examples do not validate diagnosis in production. See the separate version-pinned
[data capability and evidence contracts](data-capabilities.md); no raw data
classifier, geo engine or operational changes are implemented.


## v0.13 transport and core service-path expansion

Use actual effective-time dependencies and direction, not architecture labels,
cell location or current topology alone. Distinguish O-RAN fronthaul timing
and synchronization from link continuity, F1 flow control from midhaul loss,
queueing from physical errors and enforcement, and OAM/active-measurement scope
from the actual service cohort. Track endpoint-scoped tunnel lifecycle, GTP-U
path events, PFCP association/session state, applied UPF forwarding disposition
and unique eligible ingress/egress. Slice selection, membership and actual
shared resource dependency need independent evidence. Distinguish DNS response,
timeout/cache cohort and application gateway status from access/core loss.
Explicitly retain multiple contributions and unresolved boundaries. The 66
draft units and 32 synthetic examples are not field-accuracy validation or
implementation of network instrumentation. No probes or queries are sent.


## v0.14 FWA qualification and experience expansion

Separate candidate forecast and actual installation/traffic-bearing serving
resource, compatible measured service and policy criterion. Propagation models
require geometry, frequency, scenario, material/height uncertainty and local
calibration; no exact premise prediction is provided. Distinguish actual
eligible radio resources and power/quality from nominal rate, actual demand
and profile enforcement. Local Wi-Fi/mesh/wired boundaries, gateway health,
cellular WAN, transport/core and application delivery can independently differ.
Test results require comparable scope and existing permitted measurements.
Preserve independently qualified customer-service observations, exposure,
pseudonymous effective-time relationships and coverage; absence of telemetry
is not customer downtime, and technical risk is not churn prediction. The
72 drafts and 43 synthetic examples do not provide a live qualification model,
actual device diagnostics, production data integration or field-accuracy claim.

## v0.15 geospatial intelligence

The spatial pack adds 80 draft units and 80 synthetic positive fixtures while preserving v0.3 schemas and all prior units. The cross-domain LTE/NR scope requires qualified aggregate locations, zone and cohort context, actual versus candidate cell/path/model, effective window and measurement semantics. Privacy suppression, uncertainty and unobserved outcomes remain unknown. Public H3 documentation, GeoParquet, the OGC abstract specification and methodological references supplement telecom protocol/model sources; their scopes explicitly distinguish technical context from normative troubleshooting rules. No GIS join, individual tracking, actual model, statistical test or outage exposure computation is implemented.

## v0.16 temporal intelligence

The temporal pack adds 80 draft units and 80 synthetic positive fixtures while preserving v0.3 schemas and all prior units. Coarse LTE/NR scope requires actual deployed release, metric version, event/collection/ingestion/effective time, complete intervals, eligible denominator and compatible baseline. Alarm state is not service state; correlation and chronological order are not causal attribution; as-of forecasts and matured observed outcomes are distinct. Privacy-qualified aggregate cohorts preserve failed, served, unknown and suppressed. Business priority policy, criticality and outcome context are independently supplied external inputs. NIST and published forecast/counterfactual methodology are scoped public context, not normative rules. No algorithm for detection, causal estimation, forecasting, priority ranking or data collection is implemented.
