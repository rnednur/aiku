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
