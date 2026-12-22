# Reusable telecom data capability catalog (experimental v0.1)

A data capability is a **versioned semantic contract** for an evidence-producing
function, not a database table, query, vendor counter or authorization token.
An operator can implement the same contract against different data platforms
and datasets using approved OKF capability and connector implementations.

The synthetic [example catalog](../examples/capabilities/telecom.yaml) contains
24 primitive metadata contracts across network context, PM, RF, procedures,
resource/delivery, IMS/media, transport and quality/cohorts; and four composite
flag contracts for two investigation recipes. Its 24 logical source contracts
are synthetic IDs, not real source tables. The example is not a complete
telecom semantic model or actual running data service.

| Family | Illustrative reusable primitives |
|---|---|
| Network context | Cell PM, topology, effective configuration, availability, fault episodes, change history |
| Radio and service | Radio quality, scheduling events, radio delivery attempts, access outcomes, bearer inventory, demand, unique delivery |
| Procedures | UE capability context, session resources, directed mobility |
| IMS and media | IMS registration, SIP dialog events, media negotiation, RTP receiver reports, media boundary reports |
| Other context | Transport quality, modeled quality estimates, qualified historical cohort data |

A primitive advertises source IDs/revisions, typed required scope fields, result
grain and named record output semantics, not an actual table schema or result.
A composite depends on primitives or other acyclic composites and declares a
specific normalized flag output. A graph dependency is a semantic prerequisite,
not a query plan or statement of evidential independence.

```mermaid
flowchart LR
  B[Bearer inventory] --> SCG[Secondary-leg corroboration]
  D[Unique delivery outcomes] --> SCG
  S[Scheduler events] --> SCG
  Q[Eligible demand] --> SCG
  B --> V[Voice-direction corroboration]
  D --> V
  SIP[Dialog and media negotiation] --> V
  RTP[Receiver and boundary reports] --> V
  SCG --> E1[AIKU evidence flag]
  V --> E2[AIKU evidence flag]
```

The two distinct AIKUs share **bearer inventory** and **delivery outcomes**,
while retaining their own scope, output predicate, confounders and independent
derivation. The catalog records dependency ID/revision and source ID/revision;
source field definitions, actual authorized connectors, typed returned rows,
transform logic, source quality and execution authorization remain external.

## Implemented planning-only checks

- Validate the [catalog schema](../src/aiku/schemas/data-capabilities.schema.json),
  unique IDs, exact revisions, dependency references and absence of cycles.
- Require primitive record outputs and no dependency edges; composite flag
  contracts require dependencies and exact flag semantics. Composite declared
  sources and typed scope must include the dependencies' requirements.
- A [pinned evidence overlay](../examples/evidence-bindings/ims-voice-catalog.yaml)
  adds catalog ID/version and capability version. Every binding is matched to
  the actual AIKU evidence ID and predicate as before; the catalog must also
  match the composite output ID/unit, exact source ID set and scope field set.
- A pinned overlay requires its catalog file. The earlier unpinned v0.10 example
  remains supported as planning-only symbolic metadata; supplying a catalog
  to an unpinned overlay is rejected rather than claiming compatibility.
- Preserved true or false evidence is not re-requested. Unknown bound evidence
  receives ordered, unique dependency metadata. All plans are inert, synthetic,
  non-authorizing; a catalog reference match does not prove a capability exists
  or can be called in a deployed OKF harness.

```sh
aiku validate-capabilities --catalog examples/capabilities/telecom.yaml
aiku evidence-plan knowledge/packs/ims-voice \
  --observation examples/evidence-bindings/voice-incomplete-observation.yaml \
  --unit ims.voice.media-one-way \
  --bindings examples/evidence-bindings/ims-voice-catalog.yaml \
  --capabilities examples/capabilities/telecom.yaml
```

Try the same catalog with the existing multi-connectivity pack, using
`examples/evidence-bindings/nr-multiconnectivity-catalog.yaml` and
`examples/evidence-bindings/incomplete-observation.yaml` for unit
`nr.mc.scg-active-no-data`. The legacy unpinned overlay is unchanged.
See [voice direction recipe](../examples/recipes/voice-direction-gap.md)
and [SCG active no data recipe](../examples/recipes/scg-service-gap.md).
The pinned multiconnectivity overlay uses revision 0.2.0; its versioned
recipe remains the illustrative 0.1.0 Markdown document.

## Production extension (proposed, not implemented)

In a private OKF catalog, resolve each capability to an adapter with explicit
access and purpose policy, approved source/schema revision, unit-aware field
definitions and query template version; validate typed result rows with
timestamps, grain, direction, eligibility, numerator/denominator, missingness
and provenance. Have your harness govern actual scope values, credentials,
read-only restrictions, query budgets and privacy. Do not embed arbitrary SQL,
URLs, auth tokens or operator-specific names in public AIKU or capability packs.
No scope values or real source metadata are collected by the reference planner.

The actual investigation would collect reusable evidence using those adapters,
perform reviewed transforms and joins, then populate versioned observations.
Record source snapshot, semantic mapping, transformation, query/hash, row
coverage and capability version with each evidence assertion; preserve known
refutations and omit unresolved assertions. Reuse eligible raw facts without
treating repeated use as independent corroboration. Cache by exact typed scope,
source snapshot, semantic revision and observation freshness, not capability
name alone. Deduplication in the sample is only dependency metadata per evidence
item; cross-item query scheduling, caching and policy are not implemented.

Before production use, define approved source mappings, typed input/output
result schemas, actual OKF/API bindings, capability discovery and ACLs,
measurement quality validation, independent evidence and field evaluation.


## v0.12: catalog revision 0.2.0 and QoS recipe

The [expanded catalog](../examples/capabilities/telecom-v0.2.yaml) preserves all
28 v0.1.0 contract definitions and their logical sources without alteration.
The earlier file remains available for exact version-pinned overlays.

| Addition | Kind |
| --- | --- |
| `synthetic.qos_profile` | Primitive: effective configuration and characteristics |
| `synthetic.packet_delay_observations` | Primitive: qualified directional timing and boundary metadata |
| `synthetic.corroborate_qos_pdb` | Composite: scoped corroboration |
| `synthetic.discriminate_qos_pdb` | Composite: distinguish applicability/measurement confounders |

Total: 26 primitive and 6 composite capabilities (32), 26 logical sources.
The composites reuse existing bearer inventory, demand, scheduler events and
unique delivery contracts. All remain symbolic; the actual schema for raw
operator queries, joins, classifiers, authorization and adapters is outside this
prototype. See the [QoS recipe](../examples/recipes/qos-pdb-gap.md) and
[pinned evidence overlay](../examples/evidence-bindings/qos-latency-catalog.yaml).

```sh
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.2.yaml
aiku evidence-plan knowledge/packs/qos-latency \
  --observation examples/evidence-bindings/qos-incomplete-observation.yaml \
  --unit qos.lat.pdb-exceedance \
  --bindings examples/evidence-bindings/qos-latency-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.2.yaml
```

The incomplete observation retains missing e2/e3 as unknown and returns the
two dependency graphs. It never acquires data or grants collection/execution.


## v0.13: catalog revision 0.3.0 and service-path attribution

[Catalog revision 0.3.0](../examples/capabilities/telecom-v0.3.yaml) preserves all
32 earlier capability definitions and 26 logical sources. Four new primitives
and four new composites extend the catalog to 40 capabilities (30 primitive,
10 composite) and 30 logical sources. Older catalog files remain available
for exact version-pinned bindings.

| New primitive | Required semantics |
| --- | --- |
| `synthetic.session_path_binding` | Effective-time pseudonymous session-to-directional path linkage with observed endpoint and applicability context |
| `synthetic.path_interface_inventory` | Effective hop/interface, logical/physical dependency and class/queue mapping |
| `synthetic.interface_traffic_events` | Qualified interface/queue outcome, utilization, counter and discontinuity context |
| `synthetic.core_user_plane_events` | Effective scoped core user-plane state, disposition and qualified boundary outcome context |

Both recipes require typed session and path tokens, direction and time window.
The binding of a session to a path is an independent semantic prerequisite;
token name/type matching alone does not validate real joins or authorize data.
The two composite pairs request independently corroborated and discriminating
evidence for `net.path.transport-boundary-loss` and
`net.path.upf-forwarding-gap`. They reuse seven primitives, including earlier
transport quality, demand, bearer inventory, packet timing and unique delivery.
The transport recipe additionally needs interface and radio delivery outcomes;
the UPF recipe additionally needs scoped core events, QoS and session resources.

- [Transport boundary loss recipe](../examples/recipes/transport-boundary-loss.md)
  and [overlay](../examples/evidence-bindings/transport-boundary-catalog.yaml).
- [UPF forwarding gap recipe](../examples/recipes/upf-forwarding-gap.md)
  and [overlay](../examples/evidence-bindings/upf-forwarding-catalog.yaml).

```sh
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/transport-boundary-loss-incomplete.yaml --unit net.path.transport-boundary-loss --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/upf-forwarding-gap-incomplete.yaml --unit net.path.upf-forwarding-gap --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```

The two plans preserve missing corroboration/discrimination as unknown and emit
inert dependency metadata. Provenance, actual effective joins, query logic and
scope authorization must still be implemented in a private harness.


## v0.14: catalog revision 0.4.0 and FWA premise service evidence

[Catalog revision 0.4.0](../examples/capabilities/telecom-v0.4.yaml) preserves all
40 earlier capability definitions and 30 logical sources. Six new primitives
and six composites extend it to 52 capabilities (36 primitive, 16 composite)
and 36 logical sources. Older versions are retained for exact pins.

| New primitive | Required semantics |
| --- | --- |
| `synthetic.fwa_service_binding` | Effective-time premise/gateway to actual session, cell and directional path linkage with shared-resource and ambiguity context |
| `synthetic.premises_geometry` | Qualified geometry, source/revision, horizontal/vertical reference, uncertainty and installation/obstruction context; missing material/height explicit |
| `synthetic.qualification_forecast` | Candidate resource, model version, forecast distribution, capacity and effective abstract criterion; not measured service or eligibility decision |
| `synthetic.gateway_health` | Existing authorized lifecycle/protection/resource state with completeness; no real identifiers or actions |
| `synthetic.home_link_quality` | Actual local link, Wi-Fi/mesh/wired scope, association and qualified eligible delivery |
| `synthetic.fwa_service_experience` | Existing observed premise-boundary service/test method, demand, outcome and coverage |

The three recipe pairs separately request e2/e3 for post-install qualification
calibration, local Wi-Fi boundary and busy-hour shared radio service. They share
nine primitives, including the existing effective session-path binding,
transport quality, radio quality, demand and unique delivery. All plans require
pseudonymous premise, gateway, actual session, cell, path, local-link, direction
and time; qualification also needs a distinct candidate-cell scope. Match
effective-time relationships and actual boundaries independently. Scope
field matching alone is not a join or validation of actual raw results.

- [Qualification calibration](../examples/recipes/fwa-qualification-calibration.md)
  and [overlay](../examples/evidence-bindings/fwa-qualification-catalog.yaml).
- [Home Wi-Fi versus WAN](../examples/recipes/fwa-home-wifi-boundary.md)
  and [overlay](../examples/evidence-bindings/fwa-home-wifi-catalog.yaml).
- [Busy-hour capacity](../examples/recipes/fwa-busy-hour-capacity.md)
  and [overlay](../examples/evidence-bindings/fwa-busy-hour-catalog.yaml).

See the [FWA pack](../knowledge/packs/fwa-experience/README.md) for CLI calls
and the [premise fingerprint walkthrough](../examples/fwa/fingerprint-walkthrough.md).
The qualification recipe applies to installed comparable service, not
pre-sale unknown service; missing input remains unknown. No queries, active
tests, geometry calculations, policy decisions or customer models are invoked.

## v0.5.0: spatial evidence contracts

The [versioned catalog](../examples/capabilities/telecom-v0.5.yaml) preserves all 52 earlier capabilities and 36 source contracts, adding 8 primitive/8 composite contracts (68 total: 44 primitive, 24 composite; 44 sources). New logical primitives are spatial grid context, sample binding, RF/service observations, exposure, prediction, dependency, mobility aggregates and context inventory. Four paired corroboration/discriminator recipes cover [coverage](../examples/recipes/geo-coverage.md), [residual cluster](../examples/recipes/geo-residual.md), [outage](../examples/recipes/geo-outage.md) and [corridor mobility](../examples/recipes/geo-corridor.md). All require a zone, eligible aggregate cohort, actual cell, direction and window; residual adds separate candidate-cell/model tokens, outage actual path, corridor corridor token. The exact transitive scope and source set are verified against the pinned catalog. Scope metadata does not prove a valid spatial intersection, actual serving relation, deduplication or statistical independence. The private harness must independently qualify those relationships and privacy controls. No real GIS, query, exact location, prediction, customer record or execution is included.

## v0.6.0: temporal and business-context evidence contracts

The [versioned catalog](../examples/capabilities/telecom-v0.6.yaml) preserves all 68 earlier capabilities and 44 source contracts, adding 8 primitive/12 composite contracts (88 total: 52 primitive, 36 composite; 52 sources). New logical primitives are qualified time series, collection quality, baseline artifacts, episode ledger, effective intervention context, forecast artifacts, cohort burden and abstract business policy context. Six paired corroboration/discriminator recipes cover [silent service](../examples/recipes/temporal-silent-degradation.md), [alarm flapping](../examples/recipes/temporal-alarm-flapping.md), [change regression](../examples/recipes/temporal-change-regression.md), [future service risk](../examples/recipes/temporal-service-forecast.md), [chronic cohort burden](../examples/recipes/temporal-cohort-degradation.md) and [priority uncertainty](../examples/recipes/temporal-priority-uncertainty.md). Each requires actual cell, aggregate cohort, metric identity, direction and window; matching baseline requires explicit reference token and period, flapping an episode scope token, change a distinct effective change and comparison cohort token, forecast explicit origin/target interval and forecast token, priority an effective policy token. Typed scopes validate metadata only, not temporal ordering, comparison validity, actual lineage, authorization or independently qualified inputs. No live time-series data, personal record, prediction, causal estimator, economic calculation or policy execution is included.


## v0.7.0: site energy and investment evidence contracts

The [versioned catalog](../examples/capabilities/telecom-v0.7.yaml) retains all 88 previous capabilities and 52 sources and adds 12 primitives and 12 composite contracts (112 capabilities: 64 primitive, 48 composite; 64 logical sources). Each new composite has four independent outputs: the generic qualified symptom, case observation, independent corroboration and discriminator. All four outputs have exact bindings for each of 12 draft units (48 new predicates, 84 cumulatively). Providing an output route grants no authority, and a single composite call/record is not assumed to establish independence among its outputs.

Primitives separate meter intervals, meter/asset hierarchy, unique delivered volume, window-distinct aggregate activity, resource demand, facility environment/subsystems, actual state history, service guardrails, cluster dependencies, matched comparator, scenario artifacts and abstract policy. Shared scope requires an explicit boundary token and closed UTC interval; service, population, site/cluster membership, comparison, scenario and policy tokens and typed times must be independently resolved. The private harness must validate source access, measurement definitions, effective time, eligibility, topology, matching, completeness, privacy and source lineage.

The [offline arithmetic example](../examples/energy-accounting/qualified-site.json) is synthetic-only; the `energy-accounting` CLI requires attested qualified aggregate facts and outputs decimal-string numeric ratios or unknown, without setting any evidence assertion. It is not a general connector, validated economic model, telemetry normalizer or energy state controller.


## v0.8.0: investigation evidence and review lineage

The [versioned catalog](../examples/capabilities/telecom-v0.8.yaml) retains all 112 previous capabilities and 64 logical source contracts and adds ten primitives and ten composites (132 capabilities: 74 primitive / 58 composite; 74 sources). Ten new four-output composites bind 40 required evidence assertions, bringing the cumulative count to 124 across 40 units. Independently qualify every assertion; a common composite route is not proof of independent sources.

The investigation primitives separate trigger episode, active/reviewed case snapshot, effective scope, qualified aggregate impact, approved policy, queue quota/attempt history, evidence quality, candidate contract snapshot, independent reviewed outcomes and sanitized trace lineage. Metadata scope fields include case/scope/window, episode, as-of, policy, versioned candidate set, outcome interval and trace token as appropriate. They do not supply real approvals, scope matches, data lineage, actual query costs or task dispatch permissions. The offline [investigation planner](investigation-planning.md) exposes exact-pinned metadata only for unknown required predicates on unresolved compatible supplied candidates; no source invocation or state mutation.
