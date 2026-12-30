# AIKU: Autonomous Network Knowledge Packs

A draft, vendor-neutral contract for publishing machine-consumable network engineering knowledge alongside equipment software releases. AIKU separates **equipment behavior and intervention knowledge** (vendor or validated engineering evidence) from **operator context, objectives and policy**. Consumers can retrieve candidate hypotheses, request discriminating evidence, and present traceable intervention recommendations.

This is an independent, experimental reference implementation. It is not an adopted industry standard, a vendor-supported playbook, or a production network controller. All examples are synthetic and deliberately do not contain real parameter names or executable commands.

## Quick start

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e .
aiku validate examples/packs/demo-ran
aiku search examples/packs/demo-ran --observation examples/observation.yaml --top-k 5
aiku assess examples/packs/demo-ran --observation examples/observation.yaml --unit ran.interference.001
aiku ontology
aiku validate-catalog examples/packs/demo-ran --catalog examples/catalogs/demo-ran.yaml
aiku resolve-parameter examples/packs/demo-ran --catalog examples/catalogs/demo-ran.yaml --observation examples/observation.yaml --parameter ran.interference.coordination
aiku graph examples/packs/demo-ran --catalog examples/catalogs/demo-ran.yaml --observation examples/observation.yaml --start parameter:ran.interference.coordination --depth 2
python -m unittest discover -s tests -v
```

## Vendor and real-data integration (for coding agents)

Start with the [coding-agent integration runbook](docs/agent-vendor-data-integration.md)
and [private mapping work-item template](docs/templates/agent-mapping-work-item.md).
They guide authorized vendor document intake, table metadata discovery, exact
route-to-source mapping, private OKF connector/recipe implementation, and
independent field validation. The v0.124.0 catalog is a complete **synthetic
calculated-evidence implementation** of its 3,671 required routes, not a
production data integration. Keep proprietary mappings and data in approved
private environments; do not publish them in this repository.

## Design

| Layer | Responsibility |
|---|---|
| Pack manifest | Provenance, schema/pack versions, vendor/product compatibility, unit inventory |
| Knowledge unit | Symptom fingerprint, hypotheses, evidence, parameter dependencies, interventions, contraindications, safety and rollback |
| Retrieval | Deterministic fingerprint scoring and applicability filtering; evidence-aware search results are candidates, not causal conclusions |
| Assessment | Tri-state evidence checks; unknown or failed gates prevent recommendation eligibility |
| Canonical catalog (v0.2) | Shared parameter/metric identities, release-specific mapping resolution and context-filtered typed relationship traversal |
| Operator harness | Supplies trusted observations and applies its own authorization, business-impact policies and execution guardrails; not implemented here |

- [Knowledge taxonomy and ontology v0.2](docs/ontology.md)
- [Catalog schema](src/aiku/schemas/catalog.schema.json)
- [Machine-readable relationship vocabulary](src/aiku/schemas/ontology.v0.2.json)
- [Knowledge coverage plan](docs/knowledge-coverage.md)
- [Specification draft (v0.1 pack)](docs/specification.md)
- [Architecture & roadmap](docs/architecture.md)
- [Manifest schema](src/aiku/schemas/pack.schema.json)
- [Knowledge-unit schema](src/aiku/schemas/unit.schema.json)
- [Observation schema](src/aiku/schemas/observation.schema.json)

The examples are synthetic: interference and congestion can both create throughput degradation. Retrieval can surface both competing hypotheses; only evidence-supported, compatible candidates with satisfied prerequisites become *eligible for operator review*. Nothing executes changes.

## Public research packs (v0.3–v0.19)

The first [NR downlink throughput research collection](knowledge/packs/nr-dl-throughput/README.md) contains 34 distinct public-standard-anchored, unvalidated engineering hypotheses, 78 normalized evidence flags and 12 public references. Each unit provides competing hypotheses, discriminating evidence, confounders, a read-only investigation and validation criteria. This is not a vendor-certified intervention library. See the [v0.3 profile specification](docs/public-research-packs.md).

The [NR uplink throughput research collection](knowledge/packs/nr-ul-throughput/README.md) adds 48 draft hypotheses, 108 normalized evidence flags and 12 public standards editions without changing the v0.3 schema or eligibility rules. It distinguishes UE power and path loss, uplink-specific interference, PUSCH scheduling and HARQ, UE buffer and grant behavior, capability, mobility, protocol overhead and post-radio service paths. The two throughput collections contain 82 distinct draft AIKUs. These are proposed diagnostic mechanisms, not field-validated troubleshooting actions.

The [NR RF coverage, interference and beam management collection](knowledge/packs/nr-rf-coverage/README.md) adds 62 draft hypotheses, 190 composite evidence-request flags and 15 public technical references. It covers propagation and indoor/outdoor coverage, antenna footprint, receiver/interference mechanisms, identity and dominance, beam recovery, and measurement/prediction discrepancies. Across the first three research packs there are 144 draft AIKUs. No field validation or operational execution is claimed.

The [NR mobility and handover collection](knowledge/packs/nr-mobility/README.md) adds 60 draft hypotheses, 184 composite evidence/control flags and 13 public technical references. It separates measurement, directed neighbor eligibility, Xn/NG preparation, radio execution, user-plane continuity, MRO, idle/inter-system/conditional mobility, secondary-leg changes and evidence-quality alternatives. The first four public research packs contain 204 draft AIKUs. All remain unvalidated.

The [NR capacity, congestion and scheduler collection](knowledge/packs/nr-capacity/README.md) adds 48 draft hypotheses, 148 evidence/control flags and 15 public technical references, focusing on cell and resource-pool service pressure, control and access opportunities, traffic eligibility, load redistribution and capacity/evidence residuals. The first five public research packs contain 252 draft AIKUs. The pack does not implement a capacity estimator or a scheduler optimizer.

The [NR/5GS accessibility, retainability and chronic fault collection](knowledge/packs/nr-reliability/README.md) adds 62 draft hypotheses, 190 evidence/control flags and 19 public standards references. It distinguishes random access and RRC outcomes, NAS registration, session and bearer establishment, abnormal releases, shared dependencies, alarm lifecycle, actual service restoration, chronic/silent degradation and incomplete evidence. The first six public research packs contain 314 draft AIKUs. The pack uses approved procedure metadata only; no secrets, live credentials, raw trace parser, automatic diagnosis, or changes.

The [NR HARQ, BLER and radio reliability collection](knowledge/packs/nr-harq-reliability/README.md) adds 56 draft hypotheses, 172 composite evidence/control flags and 15 public standards references. It separates initial and unresolved DL/UL block outcomes, feedback and timing, format and RF context, MAC/RLC/PDCP recovery, mobility and measurement confounding. The first seven public research packs contain 370 draft AIKUs. The flags are evidence requests, not raw counters, automated classifiers, or recommendations to alter timers, MCS or retry limits.

The [NR SA/NSA, multi-connectivity and carrier aggregation collection](knowledge/packs/nr-multiconnectivity/README.md) adds 54 draft hypotheses, 166 composite flags and 22 public mechanism references. It separates architecture and capability, secondary-node preparation, SCG failure/recovery, SCell configuration and activation, cross-carrier scheduling, bearer routing and unique delivery. The first eight public research packs contain 424 draft AIKUs. Actual MR-DC variant, role, release and configuration must be established; NR technology matching alone is insufficient.

The [IMS voice, VoLTE/VoNR and audio quality collection](knowledge/packs/ims-voice/README.md) adds 54 draft hypotheses, 166 composite flags and 27 public technical references for registration, call setup, EPS bearers and 5GS flows, RTP delivery/quality, mobility and retainability. Nine public research packs contain **478 draft AIKUs**. No audio, payload, subscriber identifiers or real traces are included. Standards document mechanisms, not authored diagnostic accuracy.

The [LTE/EPS and NR/5GS QoS and latency collection](knowledge/packs/qos-latency/README.md) adds 54 draft hypotheses, 166 evidence/control flags and 32 public mechanism references. Ten public research packs now contain **532 draft AIKUs**. It separates class identity and effective profile, admission and rate guarantees, scheduling, packet loss and qualified scoped delay, transport attribution and reporting artifacts. Operator-specific 5QI mappings require actual authorized configuration; PDB is not application latency or RTT.

The [transport, core and service-path collection](knowledge/packs/transport-core/README.md) adds 66 draft hypotheses, 202 evidence/control flags, 39 pinned technical references and 32 synthetic examples. Eleven public research packs now contain **598 draft AIKUs**. It separates physical/fronthaul timing, midhaul and packet transport, routing/OAM, GTP-U lifecycle, core forwarding, slicing, DNS/application boundaries and multi-domain service evidence. The actual effective-time dependency and direction must be established independently.

The [FWA qualification and experience collection](knowledge/packs/fwa-experience/README.md) adds 72 draft hypotheses, 220 evidence/control flags, 49 pinned technical references and 43 synthetic examples. Twelve public research packs now contain **670 draft AIKUs**. It separates model/qualification, actual installation/building sensitivity, cellular RF/capacity, gateway, Wi-Fi/LAN, path/application delivery and qualified premise-time service/cohort evidence. No real qualification model, customer prediction or active tests are implemented.

The [geospatial network intelligence collection](knowledge/packs/geospatial-intelligence/README.md) adds 80 drafts, 244 evidence/control flags, 32 technical or methodological references and 80 synthetic examples. Thirteen public research packs now contain **750 draft AIKUs**. Distinguish spatial join quality, measured coverage, actual serving footprints, corridor/POI cohorts, compatible model residuals, outage exposure and statistical uncertainty. No live geospatial analytics, prediction, individual mobility tracking or field validation is implemented.

The [temporal network intelligence collection](knowledge/packs/temporal-intelligence/README.md) adds 80 drafts, 244 evidence/control flags, 31 technical or methodological references and 80 synthetic examples. Fourteen public research packs now contain **830 draft AIKUs**. It distinguishes time and measurement quality, seasonality, chronic and silent degradation, flapping and recovery, change attribution, forecast validity, customer cohort burden and policy-scoped business prioritization. No statistical detector, forecast, causal estimator, financial score or automated decision is implemented.

The [site energy, capacity efficiency and investment intelligence collection](knowledge/packs/site-energy-investment/README.md) adds 48 draft units, 148 evidence/control flags and 11 public mechanism/methodology references. Fifteen public research packs contain **878 draft AIKUs**. It distinguishes physical energy accounting, qualified unique delivered volume and distinct active users, load/facility drivers, coverage and capacity obligations, local versus cluster savings, and investment uncertainty. Twelve units have all four required evidence predicates pinned to metadata recipes. A synthetic-only offline calculator computes kWh/GB, kWh/window-distinct-active-user and bit/J from qualified aggregate inputs; no connector, evidence classifier, financial model or decision authority.

The [autonomous investigation intelligence collection](knowledge/packs/investigation-intelligence/README.md) adds 36 draft units, 112 evidence/control flags and 10 public context references. Sixteen research packs contain **914 draft AIKUs**. It separates trigger and case identity, priority/queue limits, missing versus refuted evidence, review disposition, trace and independently qualified outcomes. Ten units have all four required evidence predicates pinned. An offline [investigation planner](docs/investigation-planning.md) consumes an external synthetic policy and case snapshot across packs, proposes bounded read-only evidence metadata and explains deferral or escalation. It does not schedule or dispatch work.

```sh
aiku validate knowledge/packs/nr-dl-throughput
aiku search knowledge/packs/nr-dl-throughput --observation knowledge/packs/nr-dl-throughput/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-dl-throughput --observation knowledge/packs/nr-dl-throughput/example-observation.yaml --unit nr.dl.interference
aiku validate knowledge/packs/nr-ul-throughput
aiku search knowledge/packs/nr-ul-throughput --observation knowledge/packs/nr-ul-throughput/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-ul-throughput --observation knowledge/packs/nr-ul-throughput/example-observation.yaml --unit nr.ul.power-limited
aiku validate knowledge/packs/nr-rf-coverage
aiku search knowledge/packs/nr-rf-coverage --observation knowledge/packs/nr-rf-coverage/example-observation.yaml --top-k 10
aiku assess knowledge/packs/nr-rf-coverage --observation knowledge/packs/nr-rf-coverage/example-observation.yaml --unit nr.rf.overshoot
aiku validate knowledge/packs/nr-mobility
aiku search knowledge/packs/nr-mobility --observation knowledge/packs/nr-mobility/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-mobility --observation knowledge/packs/nr-mobility/example-observation.yaml --unit nr.mob.late-handover
aiku validate knowledge/packs/nr-capacity
aiku search knowledge/packs/nr-capacity --observation knowledge/packs/nr-capacity/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-capacity --observation knowledge/packs/nr-capacity/example-observation.yaml --unit nr.cap.dl-demand-saturation
aiku validate knowledge/packs/nr-reliability
aiku search knowledge/packs/nr-reliability --observation knowledge/packs/nr-reliability/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-reliability --observation knowledge/packs/nr-reliability/example-observation.yaml --unit nr.rel.rrc-setup-timeout
aiku validate knowledge/packs/nr-harq-reliability
aiku search knowledge/packs/nr-harq-reliability --observation knowledge/packs/nr-harq-reliability/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-harq-reliability --observation knowledge/packs/nr-harq-reliability/example-observation.yaml --unit nr.harq.dl-initial-failure
aiku validate knowledge/packs/nr-multiconnectivity
aiku search knowledge/packs/nr-multiconnectivity --observation knowledge/packs/nr-multiconnectivity/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-multiconnectivity --observation knowledge/packs/nr-multiconnectivity/example-observation.yaml --unit nr.mc.scg-active-no-data
aiku validate knowledge/packs/ims-voice
aiku search knowledge/packs/ims-voice --observation knowledge/packs/ims-voice/example-observation.yaml --top-k 5
aiku assess knowledge/packs/ims-voice --observation knowledge/packs/ims-voice/example-observation.yaml --unit ims.voice.media-one-way
aiku validate knowledge/packs/qos-latency
aiku search knowledge/packs/qos-latency --observation knowledge/packs/qos-latency/example-observation.yaml --top-k 5
aiku assess knowledge/packs/qos-latency --observation knowledge/packs/qos-latency/example-observation.yaml --unit qos.lat.pdb-exceedance
aiku validate knowledge/packs/transport-core
aiku search knowledge/packs/transport-core --observation knowledge/packs/transport-core/example-observation.yaml --top-k 5
aiku assess knowledge/packs/transport-core --observation knowledge/packs/transport-core/example-observation.yaml --unit net.path.transport-boundary-loss
aiku validate knowledge/packs/fwa-experience
aiku search knowledge/packs/fwa-experience --observation knowledge/packs/fwa-experience/example-observation.yaml --top-k 5
aiku assess knowledge/packs/fwa-experience --observation knowledge/packs/fwa-experience/example-observation.yaml --unit fwa.exp.home-wifi-bottleneck
aiku validate knowledge/packs/geospatial-intelligence
aiku search knowledge/packs/geospatial-intelligence --observation knowledge/packs/geospatial-intelligence/example-observation.yaml --top-k 5
aiku assess knowledge/packs/geospatial-intelligence --observation knowledge/packs/geospatial-intelligence/example-observation.yaml --unit geo.int.confirmed-dead-zone
aiku validate knowledge/packs/temporal-intelligence
aiku search knowledge/packs/temporal-intelligence --observation knowledge/packs/temporal-intelligence/example-observation.yaml --top-k 5
aiku assess knowledge/packs/temporal-intelligence --observation knowledge/packs/temporal-intelligence/example-observation.yaml --unit time.int.silent-service-degradation
```

## Experimental evidence-to-recipe planning

The [optional evidence-binding overlay](docs/evidence-bindings.md) connects an exact AIKU evidence predicate to symbolic recipe, capability and source IDs in a separate versioned, synthetic overlay. The planner identifies missing evidence, preserves refutations and emits inert binding suggestions, not queries or authorization. Operator/vendor specifics remain outside the public pack. No OKF adapter, live data or recipe execution is implemented.

```sh
aiku evidence-plan knowledge/packs/nr-multiconnectivity --observation examples/evidence-bindings/incomplete-observation.yaml --unit nr.mc.scg-active-no-data --bindings examples/evidence-bindings/nr-multiconnectivity.yaml
```

## Reusable data capability metadata (experimental)

The [synthetic capability catalog](docs/data-capabilities.md) initially adds 24 reusable primitive and four composite contracts with pinned sources, scope, output, and acyclic dependencies. A pinned binding validates exact catalog revision, capability revision and flag semantics; the planner returns inert dependency metadata for missing evidence. Existing unpinned v0.10 bindings still work. The v0.2.0 catalog preserves all earlier contracts and adds two QoS primitives and two composite contracts (26 + 6 = 32). The v0.3.0 catalog extends these to 30 primitive and 10 composite contracts (40) with four new service-path, interface and core primitives and two additional pinned recipes. The v0.4.0 catalog adds six premises/gateway, model, local-link and experience primitives and six composites, yielding 52 capabilities (36 primitive + 16 composite) across 36 logical sources. The v0.5.0 catalog adds eight spatial primitives and eight composite contracts for four new recipes, yielding 68 capabilities (44 primitive + 24 composite) across 44 logical sources. The v0.6.0 catalog adds eight temporal primitives and twelve composite contracts for six new recipes, yielding 88 capabilities (52 primitive + 36 composite) across 52 logical sources. The v0.7.0 catalog adds twelve energy primitives and twelve composite contracts with four independently evaluated flags each (112 capabilities: 64 primitive + 48 composite; 64 sources), preserving previous contracts. The v0.8.0 catalog adds ten investigation primitives and ten composites with four independently evaluated assertions each (132 capabilities: 74 primitive + 58 composite; 74 sources), preserving all earlier contracts. Prior catalog versions remain available for exact pins. No real connector or production result contract is implemented.

```sh
aiku validate-capabilities --catalog examples/capabilities/telecom.yaml
aiku evidence-plan knowledge/packs/ims-voice --observation examples/evidence-bindings/voice-incomplete-observation.yaml --unit ims.voice.media-one-way --bindings examples/evidence-bindings/ims-voice-catalog.yaml --capabilities examples/capabilities/telecom.yaml
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.2.yaml
aiku evidence-plan knowledge/packs/qos-latency --observation examples/evidence-bindings/qos-incomplete-observation.yaml --unit qos.lat.pdb-exceedance --bindings examples/evidence-bindings/qos-latency-catalog.yaml --capabilities examples/capabilities/telecom-v0.2.yaml
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/transport-boundary-loss-incomplete.yaml --unit net.path.transport-boundary-loss --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/upf-forwarding-gap-incomplete.yaml --unit net.path.upf-forwarding-gap --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-qualification-calibration-gap-incomplete.yaml --unit fwa.exp.qualification-calibration-gap --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-home-wifi-bottleneck-incomplete.yaml --unit fwa.exp.home-wifi-bottleneck --bindings examples/evidence-bindings/fwa-home-wifi-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-busy-hour-capacity-incomplete.yaml --unit fwa.exp.busy-hour-capacity --bindings examples/evidence-bindings/fwa-busy-hour-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.5.yaml
aiku evidence-plan knowledge/packs/geospatial-intelligence --observation examples/evidence-bindings/geo-confirmed-dead-zone-incomplete.yaml --unit geo.int.confirmed-dead-zone --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku evidence-plan knowledge/packs/geospatial-intelligence --observation examples/evidence-bindings/geo-residual-spatial-cluster-incomplete.yaml --unit geo.int.residual-spatial-cluster --bindings examples/evidence-bindings/geo-residual-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku evidence-plan knowledge/packs/geospatial-intelligence --observation examples/evidence-bindings/geo-outage-exposure-incomplete.yaml --unit geo.int.outage-exposure --bindings examples/evidence-bindings/geo-outage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku evidence-plan knowledge/packs/geospatial-intelligence --observation examples/evidence-bindings/geo-corridor-mobility-gap-incomplete.yaml --unit geo.int.corridor-mobility-gap --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-silent-service-degradation-incomplete.yaml --unit time.int.silent-service-degradation --bindings examples/evidence-bindings/temporal-silent-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-alarm-flapping-incomplete.yaml --unit time.int.alarm-flapping --bindings examples/evidence-bindings/temporal-alarm-flapping-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-change-regression-incomplete.yaml --unit time.int.change-regression --bindings examples/evidence-bindings/temporal-change-regression-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-service-risk-forecast-incomplete.yaml --unit time.int.service-risk-forecast --bindings examples/evidence-bindings/temporal-service-forecast-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-chronic-cohort-degradation-incomplete.yaml --unit time.int.chronic-cohort-degradation --bindings examples/evidence-bindings/temporal-cohort-degradation-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-priority-uncertainty-gap-incomplete.yaml --unit time.int.priority-uncertainty-gap --bindings examples/evidence-bindings/temporal-priority-uncertainty-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```

## Coverage reconciliation and paired benchmark (v0.17–v0.19)

The [coverage audit contract](docs/coverage-audit.md) separates qualitative draft support, exact-pinned recipe metadata and unassessed production/data readiness. Validate an authorized external use-case register against current pack/unit versions, audit mappings and identify gaps and reused units without accessing data. The [paired benchmark](docs/evaluation-benchmark.md) provides 26 synthetic tasks, a separate rubric and deterministic paired scoring of independently reviewed labels (not LLM execution). No private catalog or mapping is published. Mock labels demonstrate arithmetic only.

```sh
aiku coverage-audit --register examples/coverage/synthetic-register.json --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
aiku evaluate-reviewed --tasks examples/evaluation/tasks.json --rubric examples/evaluation/rubric.json --arm-a examples/evaluation/mock-a-reviews.json --arm-b examples/evaluation/mock-b-reviews.json --packs-root knowledge/packs
```

## Current maturity

v0.17 introduced coverage reconciliation and a 20-case synthetic development benchmark. v0.19 extends the public synthetic register and benchmark to 13 and 26 cases respectively, covering all sixteen packs in the benchmark. 40 units have pinned routes (124 required predicates); 22 units have every required predicate bound. Qualitative support, metadata readiness and true operational readiness are distinct. Real knowledge review, model experiments, connector validation and data access remain external.

v0.16 adds temporal intelligence and six pinned aggregate evidence recipes with a synthetic [temporal evaluation and priority walkthrough](examples/temporal/decision-walkthrough.md). Actual time-series processing, forecast, counterfactual validation, business outcome estimation, policy enforcement and authorized data connectors remain external.

v0.15 adds geospatial intelligence and four pinned aggregate evidence recipes, with a synthetic [digital-twin exposure walkthrough](examples/geospatial/exposure-walkthrough.md). Actual geometry, spatial statistics, model evaluation, privacy enforcement, exposure estimation and production data connections remain external.

v0.14 adds FWA premise/qualification, radio/capacity, device/local-network and customer-service hypotheses, three additional pinned evidence recipes and an illustrative [premise fingerprint walkthrough](examples/fwa/fingerprint-walkthrough.md). Model calibration, actual spatial joins, active tests, private policies, customer impact prediction and production evaluation remain external.

v0.13 adds public research for transport/core and scoped cross-domain attribution, with 32 synthetic examples, two additional version-pinned recipe demonstrations and an effective-time session-to-path capability. Actual data connectors, path joins, fault classifiers, production evaluation and network execution remain external.

v0.12 adds 19 synthetic QoS examples and a third version-pinned evidence recipe. The QoS recipe reuses bearer inventory, demand, scheduler and delivery capabilities, and requests actual effective profile and qualified packet timing metadata. No field diagnostic validation or actual connector is included.

v0.11 adds LTE/EPS VoLTE, NR/5GS VoNR and shared IMS/media research, with 19 synthetic examples. The capability catalog is a separate metadata-only overlay. No deployed feature support, diagnosis accuracy, connector execution or network action is claimed.

v0.10 adds NR SA/NSA and multi-connectivity/CA with the existing v0.3 public knowledge contract, plus an independent experimental synthetic evidence-binding overlay. The 19 synthetic pack fixtures do not establish real diagnostic accuracy or validate real data connectors. No change execution is implemented.

v0.9 expands protocol-specific DL/UL transport-block, feedback, retransmission service, RLC/PDCP and radio-link investigations. Preserve actual block lifetimes and denominators; incomplete observations are not outcomes. The existing schema and conservative assessment engine are unchanged, with 17 synthetic fixtures for the new pack. No field accuracy, raw trace processing or network execution is claimed.

v0.8 expands the corpus with procedure-stage and fault-evidence hypotheses for NR/5GS accessibility, retainability and chronic faults. The v0.3 profile is unchanged; previous units are preserved. Composite flags require authorized independent evidence and do not implement real trace processing, alarm correlation or service-impact classification.

v0.7 expands the corpus with resource-pool capacity and congestion hypotheses. It preserves the draft v0.3 contract, conservative assessment and prior packs. The derived flags need independent human or connector evidence and are not computed from raw counters.

v0.6 expands the corpus with stage-aware mobility investigations. The draft v0.3 schema, conservative retrieval and assessment rules, and all previous units remain unchanged. Derived flags are requested engineer/connector assertions, not an automated procedure-trace parser or production MRO classifier.

v0.5 expands the corpus with RF coverage, interference, beam and spatial-evidence hypotheses, including non-fault alternatives such as censored sampling and model mismatch. The public-research v0.3 schema and conservative assessment engine remain unchanged. Case-scoped composite evidence still requires a capable authorized human or future connector; search is not a raw RF measurement classifier.

v0.4 expands the corpus with the directional NR uplink pack, keeping the v0.3 contract and all prior units unchanged.

v0.3 adds an explicitly draft public-research profile and first substantive research knowledge collection. v0.2 adds an optional versioned catalog overlay with canonical parameter and metric registration, vendor/release identity mapping, typed relationship validation and deterministic graph traversal. The v0.1 pack, retrieval and conservative assessment remain unchanged. The original examples still contain two synthetic knowledge units; the catalog has three synthetic canonical parameters, nine metric entries, and 34 declared/projected relationships. Real vendor packs, semantic search, richer causal modeling, vendor signing, full conformance suites, OKF/MCP integrations and learning are future work. No production data or vendor intellectual property is included. Licensing is not yet specified.

### v0.18 energy arithmetic and full-evidence planning

```sh
aiku energy-accounting --input examples/energy-accounting/qualified-site.json
aiku evidence-plan knowledge/packs/site-energy-investment --unit site.en.energy-per-gb --observation examples/evidence-bindings/site-energy-energy-per-gb-unresolved.yaml --bindings examples/evidence-bindings/site-energy-energy-per-gb-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
```

Offline arithmetic requires matched time and scope, explicit complete/nonoverlapping energy, unique volume and/or window-distinct activity. Unknown remains null; output state is computed, not an asserted fault/saving. See the [pack README](knowledge/packs/site-energy-investment/README.md).

### v0.19 read-only investigation review planning

```sh
aiku investigation-plan --input examples/investigation/queue-snapshot.json --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
```

The caller owns scoped trigger and candidate selection, policy and live execution. The snapshot planner validates exact revisions, prioritizes eligible cases, defers exact duplicates or budget-blocked cases, and proposes only unknown required evidence metadata for unresolved compatible candidates. It never authorizes collection or dispatch; see [contract and examples](docs/investigation-planning.md).

### v0.20 synthetic vendor overlay and typed evidence handoff

[Vendor overlay and evidence-result integration](docs/vendor-overlay-integration.md) introduces exact-pinned source-native metadata, versioned harness recipe mappings, typed evidence requests, safe collection grouping and deterministic result replay. The [synthetic pilot](examples/integration) exercises a partially bound multi-connectivity AIKU and a fully bound energy AIKU. It validates six evidence requests and ten logical source mappings; no actual vendor documents, connectors, execution engine or network data are provided. The 914 draft units and existing logical binding coverage are unchanged. Use `aiku validate-overlay`, `aiku compile-evidence` and `aiku replay-evidence` as described in the integration guide.

### v0.21 local vendor-document onboarding

[Vendor-document onboarding](docs/vendor-document-onboarding.md) adds an offline dictionary importer, exact excerpt anchoring for externally proposed text claims, release-specific counter/parameter/feature definitions, explicit review and conflict/dependency checks, and reviewed draft logical-source mappings. The [invented pilot](examples/onboarding) validates eight candidates and two existing SCG evidence routes. Private-review inputs and generated files must remain outside Git; private mode cannot export a runtime overlay. Synthetic-only compatible drafts can be projected to the v0.20 synthetic overlay contract. No vendor manuals, live data, model calls, or operational authority are included; public corpus and route coverage remain unchanged.

### v0.22 local metadata-only data-source discovery

[Data-source discovery](docs/source-discovery.md) matches exact-pinned logical source profiles to exported, local table/column metadata; optionally incorporates v0.21 reviewed native definitions; identifies structural gaps and ambiguous candidates; checks declared exact-grain one-to-one joins; and produces explicit review-only reusable source and recipe binding drafts. The [synthetic pilot](examples/discovery) combines four source profiles with eight invented tables and distinguishes missing logical routes from missing requirement profiles. No database connections, data rows, SQL, LLM calls or execution are included. Real metadata and draft outputs remain private and outside Git. The 914 draft AIKUs and existing logical route coverage are unchanged.

### v0.23 RAN logical evidence expansion

[Evidence authoring and coverage](docs/ran-evidence-expansion.md) adds a versioned, reusable logical evidence layer to every required predicate in the NR downlink throughput, uplink throughput and RF coverage packs: 144 draft units, 591 newly pinned predicates. The corpus is still 914 units and 3,671 required predicates; 715 now have exact logical routes (19.5%), across 184 units, including 166 fully bound units. The [v0.9 catalog](examples/capabilities/telecom-v0.9.yaml) preserves earlier contracts and adds 31 normalized comparison sources, 31 primitive contracts and 239 grouped composite contracts. Three shared draft recipe families and [31 typed source profiles](examples/source-profiles/ran-v0.23.yaml) support metadata-only discovery of normalized comparison views. These are structural draft bindings, not executable queries, real vendor counter definitions, verified data availability, evaluated evidence or operational readiness. The [coverage report](examples/coverage/logical-v0.23.json) is reproducible with `aiku evidence-coverage`.

### v0.24 mobility, capacity, reliability and HARQ logical evidence expansion

[Four-pack RAN evidence expansion](docs/ran-evidence-v024.md) extends the version-pinned authoring approach to all 226 draft units and 904 required predicates in NR mobility, capacity, reliability and HARQ reliability. Across the unchanged corpus of 914 units and 3,671 required predicates, 1,619 now have pinned logical routes (44.1%); 410 units have a pinned route, and 392 are fully bound. The [v0.10 catalog](examples/capabilities/telecom-v0.10.yaml) reuses all 31 comparison-source families introduced in v0.23 and adds 14 more precise normalized source contracts (including procedure stages, access, control-plane outcomes, capacity budget and HARQ block/feedback lineage). Four additional shared draft recipe families, 488 grouped composite assertion contracts and the [45-profile library](examples/source-profiles/ran-v0.24.yaml) support metadata-only discovery. Nothing executes a query, confirms source availability or validates a network diagnosis. The [current coverage report](examples/coverage/logical-v0.24.json) can be reproduced with `aiku evidence-coverage`.

### v0.25 multiconnectivity, QoS/latency and transport/core evidence expansion

[Three-pack cross-domain evidence expansion](docs/ran-evidence-v025.md) completes logical routes for 174 existing units and 696 required predicates, adding 688 routes while retaining eight exact historical routes and their original catalog, recipe, source and scope pins. Across the unchanged corpus of 914 units and 3,671 required predicates, 2,307 now have pinned logical routes (62.8%); 580 units have a pinned route and 566 are fully bound. The [v0.11 catalog](examples/capabilities/telecom-v0.11.yaml) preserves prior contracts, uses 41 of the previous 45 normalized comparison families and adds 14 specialized source families for multiconnectivity, QoS/flow treatment, packet timing, queues, transport paths, tunnels, UPF, fronthaul, DNS, gateway, slice, timing and media evidence. Three additional shared draft comparison recipe families, 425 grouped composite contracts and the [59-profile library](examples/source-profiles/ran-v0.25.yaml) support continued metadata-only discovery. Nothing executes a query or establishes physical data access or operational readiness. The [current coverage report](examples/coverage/logical-v0.25.json) can be reproduced with `aiku evidence-coverage`.


### v0.26 IMS voice, FWA, geospatial and site-energy evidence expansion

[Four-pack logical evidence expansion](docs/ran-evidence-v026.md) adds 952 routes across 254 existing knowledge units, retaining 64 exact historical pins. All 1,016 required predicates in these four packs now have logical routes. The [v0.12 catalog](examples/capabilities/telecom-v0.12.yaml) preserves previous contracts and adds 11 specialized source families, 487 grouped composite contracts and four draft recipe identities, with a [70-profile comparison library](examples/source-profiles/ran-v0.26.yaml). See [corpus coverage](examples/coverage/logical-v0.26.json): 3,259 of 3,671 required predicates (88.8%). Physical data availability and production readiness remain unassessed; nothing executes a query or authorizes collection.


### v0.27 temporal and investigation intelligence — complete logical corpus coverage

[Final two-pack expansion](docs/ran-evidence-v027.md) adds 412 exact predicate routes across 116 existing units and retains 52 historical pins. The [corpus report](examples/coverage/logical-v0.27.json) now records all 914 units and 3,671 required predicates fully logically bound across all 16 packs, up from 88.8% at v0.26. The [v0.13 catalog](examples/capabilities/telecom-v0.13.yaml) and [82-profile library](examples/source-profiles/ran-v0.27.yaml) preserve earlier definitions and add 12 specialized families, 207 grouped composite contracts and two draft recipe identities. This is complete logical coverage of the existing draft corpus, not coverage of every possible telecom scenario, actual source availability, implemented calculations, production diagnostic validation or permission to act. Private, approved metadata and vendor definitions are the next step.

### v0.28 — Deterministic synthetic evidence calculation pilot

[Downlink calculation pilot](docs/evidence-calculation-v028.md) implements seven versioned, allowlisted calculators for 12 existing required predicates across PRB congestion, DL slot scarcity and weak coverage. It validates exact scope, plan/definition/source/capability/predicate digests, units, bin coverage, freshness and sample support, uses qualified ratio-of-sums and distribution comparisons, preserves unknowns, and emits the existing typed evidence-result envelope plus replay and rational calculation trace. Four [synthetic scenarios](examples/evidence-calculation/expected-summary.json) demonstrate competing hypotheses and missing sources. Illustrative criteria are not vendor/operator defaults. Logical coverage remains 3,671/3,671; implemented calculation coverage is only these 12 predicates, not actual data availability, validated diagnostics or operational authorization.

### v0.29 — Expanded deterministic NR downlink evidence calculations

[Link adaptation, scheduling and bearer-layer calculations](docs/evidence-calculation-v029.md) add 20 operations and 37 exact predicate routes for aggressive/conservative MCS, HARQ feedback, scheduler share, PDCCH pressure, RLC retransmission/reassembly and PDCP discard/reordering. This brings implemented calculation coverage to 49/140 DL predicates (35%), 12/34 DL units, and 49/3,671 overall, with 27 allowlisted calculators and 14 normalized source families. The v0.28 family remains backward compatible and all logical coverage remains unchanged. Seven [synthetic scenarios](examples/evidence-calculation-v029/expected-summary.json) demonstrate isolated, overlapping and incomplete evidence. No actual source access, vendor mapping, policy calibration, field diagnosis or collection/execution authorization is implemented.

### v0.30 — Spatial layers, beam/CSI, BWP, carrier and device evidence

[Radio feature and connectivity calculations](docs/evidence-calculation-v030.md) add 18 operations and 33 exact predicate routes for low spatial rank, actual data-beam quality, stale CSI, narrow active BWP, SCell inactivity, unsupported CA combinations, negotiated device capability and secondary DC leg loss. The expanded family implements 82/140 DL predicates (58.6%), 20/34 DL units and 82/3,671 predicates corpus-wide (2.2%), using 45 allowlisted operations and 17 normalized source families. Nine [synthetic scenarios](examples/evidence-calculation-v030/expected-summary.json) distinguish overlapping and isolated hypotheses and preserve incomplete evidence. The v0.28 and v0.29 calculation families and all historical logical routes remain intact. Criteria and feature-rate envelopes are illustrative, not standardized/vendor policy, real TBS prediction or field-calibrated diagnoses; sources and execution remain external.

### v0.31 — Interference, TDD, DRX, measurement and mobility calculations

[Direction-qualified interference, timing and mobility evidence](docs/evidence-calculation-v031.md) extends the calculation family by 12 operations and 24 exact required predicate routes across interference, TDD cross-link, DRX latency, measurement gaps, handover interruption and ping-pong. Deterministic coverage reaches 106/140 DL predicates (75.7%), 26/34 DL units and 106/3,671 corpus-wide (2.9%), with 57 calculators and 20 normalized source families. Seven [synthetic scenarios](examples/evidence-calculation-v031/expected-summary.json) distinguish the mechanisms and preserve unknown evidence. Historical calculation versions and all logical routes remain unchanged. Correlation, actual direction/event overlap, matched exposure, return follow-up and motion uncertainty comparisons are not causal attribution or vendor-calibrated diagnostics; real source mapping, raw joins, collection and network operation remain external.

### v0.32 — Complete deterministic NR downlink predicate coverage

[Transport, policy, offered-load and measurement-quality evidence](docs/evidence-calculation-v032.md) adds 17 operations and the final 34 exact routes for transport loss/flow control, QoS AMBR/MFBR, upstream/application bottlenecks, measurement artifacts and cohort mix. All 140/140 required DL predicates across 34/34 units now have allowlisted calculators (74 operations, 23 normalized source families); 140/3,671 corpus-wide (3.8%). All earlier definition families and logical pins are preserved. Nine [synthetic scenarios](examples/evidence-calculation-v032/expected-summary.json) evaluate the intended distinctions. The original measurement-artifact unit's real-degradation symptom stays unknown when reported definitions differ, even though its two artifact-specific predicates are supported; no forced diagnosis or silent knowledge revision. Application-limited headroom is evaluated only on a separate qualified recorded controlled-transfer backlog. Complete calculation coverage is not production readiness, cause attribution, physical data availability or operational authorization.

### v0.33 — Initial deterministic NR uplink throughput calculations

[Direction-separated UL power, scheduling, interference, HARQ and control evidence](docs/evidence-calculation-v033.md) implements 36/203 existing UL predicates (17.7%) across 8/48 units, using 23 versioned UL-specific calculator identities and ten source families: power limitation, UL PRB congestion, grant underallocation, interference, HARQ retransmission, SR delay, stale BSR and missed dynamic grants. The historical DL family remains at 140/140; combined deterministic coverage is 176/3,671 (4.8%) across 42 complete units. Ten [synthetic scenarios](examples/evidence-calculation-v033/expected-summary.json) include eight isolated hypotheses, normal and incomplete data. The UL family checks its own scope direction and uses the existing exact logical pins; no DL measurement substitution, native counter mappings, collection authorization or live network operations. All criteria are illustrative; upstream qualified measurement identity, pairing and normalization are assumed rather than proven by the calculator.

### v0.34 — Advanced UL power, link adaptation and timing evidence

[Advanced NR UL radio calculations](docs/evidence-calculation-v034.md) add 43 exact routes and 20 allowlisted operations for high path loss, power-control bias, power backoff/sharing, aggressive and conservative MCS, usable UL slot scarcity, cross-link interference and stale PHR. UL coverage reaches 79/203 predicates (38.9%) across 17/48 units; DL remains 140/140. Combined 219/3,671 (6.0%) predicates and 51 complete units have implemented calculations, distinct from full logical routing. All earlier exact UL pins and criteria are retained. Eleven [synthetic scenarios](examples/evidence-calculation-v034/expected-summary.json) demonstrate isolated hypotheses, normal and incomplete evidence. Criteria and matched power/format envelopes are invented, not standardized thresholds, physical-layer prediction or vendor counter mappings; actual measurement qualification and raw joins remain upstream, with no collection or execution authorization.

### v0.35 — UL sounding, spatial layers, timing and connectivity

[Advanced UL spatial and connectivity calculations](docs/evidence-calculation-v035.md) add 41 exact routes and 20 operations across SRS quality, channel aging, pathloss reference, UL rank, PUSCH repetition, timing alignment, active BWP, inactive/unsupported UL CA and UE capability. UL coverage reaches 120/203 (59.1%), 27/48 complete units, with 63 UL calculators and 17 source families. DL remains 140/140; combined 260/3,671 predicates (7.1%) and 61 full units have implemented calculations. Twelve [synthetic scenarios](examples/evidence-calculation-v035/expected-summary.json) include isolated impairments, normal and incomplete observations. Prior pins remain exact. Illustrative criteria and independently qualified synthetic measurements are not production counter mappings, channel prediction, causal attribution or operational authorization.

### v0.36 — UL receiver, control and temporal evidence

[Receiver, control and temporal calculations](docs/evidence-calculation-v036.md) add 37 exact routes and 18 operations across branch asymmetry, supplementary uplink, secondary-leg loss, configured grants, PDCCH pressure, DRX monitoring, measurement gaps, mobility interruption and HARQ process blockage. UL coverage reaches **157/203 (77.3%)**, 36/48 complete units, with 81 UL calculators and 19 source families. DL remains 140/140; combined 297/3,671 required predicates (8.1%) and 70/914 full units have implemented calculations. Eleven [synthetic scenarios](examples/evidence-calculation-v036/expected-summary.json) include isolated impairments, normal and incomplete observations. Prior pins remain exact. The calculations consume independently qualified populations, not raw network traces, vendor counter mappings, protocol state decoders or operational authorization.

### v0.37 — complete UL throughput evidence calculation coverage

[Bearer, QoS, transport and measurement calculations](docs/evidence-calculation-v037.md) add the final 46 required UL routes and 24 calculators across logical-channel prioritization, RLC retransmission/reassembly, PDCP reordering/discard, post-radio loss and queueing, AMBR/MFBR, application-limited rates, measurement artifacts and cohort composition. **Both NR throughput pilot packs now have complete required-route implementation: UL 203/203 (48/48 units), DL 140/140 (34/34 units).** Combined 343/3,671 corpus predicates (9.3%) and 82/914 units have implemented calculation routes; 179 distinct calculators (105 UL, 74 DL). Fourteen [synthetic scenarios](examples/evidence-calculation-v037/expected-summary.json) include isolated impairments, normal and missing observations; all earlier version pins remain replayable. This is implementation coverage, not field validation or operational authorization. Vendor mapping, authorized data-source normalization, measurement comparability and operator criteria are still required.

### v0.38 — initial NR capacity evidence calculations

[Capacity demand, utilization and imbalance calculations](docs/evidence-calculation-v038.md) add 48 exact required routes (12/48 complete capacity hypotheses, 25%) and 37 distinct calculator identities. Evidence distinguishes sustained DL/UL demand saturation, busy/off-peak pressure, connected density, burst queues, sector/band/site imbalance, latent capacity, offered-demand shift and growth pressure. The two throughput packs retain 343/343 implemented required routes; overall corpus implementation reaches 391/3,671 predicates (10.7%) and 94/914 complete units (10.3%), with 216 calculator identities. Fifteen [synthetic scenarios](examples/evidence-calculation-v038/expected-summary.json) include separate DL/UL scopes, normal and incomplete observations. Transfer eligibility is resolved from actual qualified cohort intersections rather than nominal resource headroom alone. The calculations are descriptive, not a capacity forecast, operational instruction or authorization.

### v0.39 — control/access capacity diagnostics

[Control, random access and admission calculations](docs/evidence-calculation-v039.md) add 40 exact routes and 31 calculator identities for PDCCH contention, aggregation-level and search-space pressure, RACH contention/opportunity/response pressure, admission/context exhaustion, control-link impairment and UL grant wait. Capacity implementation reaches 88/192 (45.8%), 22/48 complete units and 68 calculator identities. Both throughput packs retain 343/343 required routes; the corpus reaches 431/3,671 (11.7%), 104/914 full units and 247 calculator identities. Fifteen qualified [synthetic scenarios](examples/evidence-calculation-v039/expected-summary.json) include ten new isolated cases, two historical saturation cases, normal DL/UL and incomplete capture. The new control/access symptom is distinct from the historical byte-deficit symptom, and previous exact pins are retained. No real collection, scheduler reconstruction or intervention is authorized.

### v0.40 — capacity resource consumption and efficiency

[Resource-cost and efficiency calculations](docs/evidence-calculation-v040.md) add 36 exact routes and 28 calculator identities spanning HARQ and RLC repeat workload, rank and MCS mix, overhead, usable symbol loss, weak-link resource cost, allocation disparity and unused carrier aggregation. Capacity reaches **124/192 (64.6%)**, 31/48 complete units and 96 calculators. Both throughput packs retain 343/343 required routes; combined corpus coverage reaches 467/3,671 (12.7%), 113/914 full units and 275 calculator identities. Fourteen [synthetic scenarios](examples/evidence-calculation-v040/expected-summary.json) include isolated new and historical cases, normal DL/UL and incomplete capture. Resource ownership, conditional distributions, queue outcomes and CA stages reconcile against exact qualified denominators; independent conflicting or missing observations stay unknown. Previous pins are retained. The measurements and criteria are invented and give no production mapping, causal proof, collection or execution authorization.

### v0.41 — capacity QoS, demand and accessibility

[Service and capacity accessibility calculations](docs/evidence-calculation-v041.md) add 36 exact routes and 27 distinct calculator identities for GBR shortfall, QoS contention, AMBR ceilings, application demand, DL buffer starvation, transport feed, carrier unavailability, band eligibility and small-cell offload. Capacity reaches **160/192 (83.3%)**, 40/48 complete hypotheses and 123 calculators. Both NR throughput packs retain 343/343 required routes; the corpus reaches 503/3,671 (13.7%), 122/914 full units and 302 calculator identities. Fourteen [synthetic scenarios](examples/evidence-calculation-v041/expected-summary.json) include isolated cases, previous cases, normal DL/UL and incomplete capture. Policy-scope rate arithmetic, matched queue ledgers, actual carrier exposure and joint target eligibility support descriptive comparisons, with unknown retained on contradictory or incomplete data. Earlier pins are preserved; no production source mapping, causal proof, collection or execution is authorized.

### v0.42 — complete NR capacity and the three-pilot calculation milestone

[Composition, directional capacity, residuals and measurement/change calculations](docs/evidence-calculation-v042.md) add the last 32 required capacity routes and 24 distinct calculators across cohort mix, direction mismatch, efficiency residual, spillover, denominator change, aggregation aliasing, headroom residual and capacity regression. **All three NR pilot packs now have complete required-route calculation implementation: DL 140/140 (34/34 units), UL 203/203 (48/48 units), capacity 192/192 (48/48 units).** Together: 535/535 required routes and 130/130 units, with 326 distinct calculator identities across the three packs; corpus implementation reaches 535/3,671 (14.6%) and 130/914 full units (14.2%). Thirteen [synthetic scenarios](examples/evidence-calculation-v042/expected-summary.json) include isolated impairments, historical cases, normal DL/UL and incomplete observations. Exact registry equality, prior pins, typed resource/measurement reconciliation and approved existing model/change artifacts are tested. This is logical implementation coverage, not production data mapping, validated diagnostic accuracy, forecasting, causal proof or operational authorization.

### v0.43 — foundational NR RF coverage

[Foundational RF coverage calculations](docs/evidence-calculation-v043.md) introduce 60 of 248 required RF routes (15 of 62 units): dead zones, outdoor and building coverage, terrain/clutter shadows, layer eligibility, UL reachability, redundancy and corridor gaps. Four-family implementation coverage reaches **595/3,671 required routes (16.2%)**, 145/914 complete units and 372 calculator identities; DL, UL and capacity remain complete. Eighteen [synthetic scenarios](examples/evidence-calculation-v043/expected-summary.json) test exact matched RF, service, spatial, survey, eligibility and operational evidence. The family uses existing qualified terrain/backup artifacts, not a propagation simulator or field-validated network diagnostic.

### v0.44 — NR RF geometry and footprint

[RF footprint, geometry, identity and overlap calculations](docs/evidence-calculation-v044.md) add 56 required routes and 42 calculator IDs across 14 hypotheses. RF now reaches **116/248 required routes (46.8%)**, 29/62 units, and 88 calculator IDs; the completed DL, UL and capacity packs plus RF total **651/3,671 corpus required routes (17.7%)**, 159/914 complete units and 414 distinct calculator IDs. Twenty [synthetic replay scenarios](examples/evidence-calculation-v044/expected-summary.json) exercise approved extent, circular azimuth, tilt/datum, full cell/panel identity, branch calibration, power changes, availability timing, dominance, and overlap, without vendor mappings, RF simulation or execution authorization.

### v0.45 — NR RF interference intelligence

[RF interference, receiver and timing calculations](docs/evidence-calculation-v045.md) add 48 required routes and 36 calculator IDs across 12 hypotheses. RF reaches **164/248 required routes (66.1%)**, 41/62 units, 124 calculator IDs; the completed DL, UL and capacity packs plus RF total **699/3,671 corpus required routes (19.0%)**, 171/914 complete units and 450 distinct calculator IDs. Nineteen [synthetic replay scenarios](examples/evidence-calculation-v045/expected-summary.json) cover calibrated spectrum rise, actual resource overlap, clock uncertainty, UE power/PHR, reference pollution, blocking, unexplained energy, mixing compatibility, noise/receiver branches and recurring bounded episodes. Not production diagnostic validation, emitter attribution, RF simulation or operational authorization.

[PCI identity, beam and recovery calculations](docs/evidence-calculation-v046.md) add 52 required routes and 39 calculator IDs across 13 hypotheses. RF reaches **216/248 required routes (87.1%)**, 54/62 hypotheses, 163 calculator IDs; overall **751/3,671 required routes (20.5%)**, 184/914 complete hypotheses and 489 calculator IDs. Twenty [reproducible synthetic scenarios](examples/evidence-calculation-v046/scenario-manifest.json) cover explicit PCI identity reconciliation, actual SSB/data association, candidate ledgers, switching, blockage, beam-failure and recovery accounting, CSI measurement-to-use age and UL SRS/data discrepancy. Missing CSI and incomplete event capture stay unknown; no network execution is authorized.

### v0.47 — NR RF measurement and model intelligence (RF complete)

[Measurement, sampling, cohort, location, spatial and model residual calculations](docs/evidence-calculation-v047.md) add 32 required routes and 24 calculator IDs across the final eight RF hypotheses. RF is now **248/248 (100%)**, 62/62 complete hypotheses and 187 calculator IDs. Across completed NR DL throughput, UL throughput, capacity and RF, AIKU reaches **783/3,671 required routes (21.3%)**, 192/914 complete hypotheses and 513 distinct calculator IDs. Seventeen [digest-pinned synthetic scenarios](examples/evidence-calculation-v047/scenario-manifest.json) cover actual classification reconciliation, explicit censoring, fixed-composition reweighting, independent location, spatial deterioration, coherent signed model residuals and held-out calibration artifacts. Missing actual CSI/beam evidence, uncertain or sparse observations and conflicting measurement lineage fail closed; no model or network execution is authorized.

### v0.48 — NR mobility measurement and decision intelligence

[Ten mobility hypotheses](docs/evidence-calculation-v048.md) with 40 evidence routes and 31 calculator IDs cover A3/A5, TTT, filtering, hysteresis, measurement gap/object, quantity mismatch, report delivery and decision delay. Mobility: **40/240 (16.7%)**; overall **823/3,671 (22.4%)**, 202/914 hypotheses and 544 distinct calculator IDs. Synthetic, qualification-gated and read-only.

### v0.49 — NR mobility neighbor and preparation intelligence

[Ten additional mobility hypotheses](docs/evidence-calculation-v049.md) add 40 routes and 30 calculator IDs for directed neighbor relation/identity, Xn/NG signaling and rejection, admission/context compatibility, timeout and relation asymmetry. Mobility: **80/240 (33.3%)**, 20/60 complete hypotheses. Overall **863/3,671 (23.5%)**, 212/914 complete hypotheses and 574 calculator IDs. Synthetic and read-only.

### v0.50 — NR mobility execution and continuity intelligence

[Ten further mobility hypotheses](docs/evidence-calculation-v050.md) add 40 required routes and 30 calculator IDs across source command loss, synchronization, target random access, contention, UL power margin, T304, completion, path switch, forwarding and interruption. Mobility: **120/240 (50%)**, 30/60 hypotheses. Overall **903/3,671 (24.6%)**, 222/914 hypotheses, 604 calculator IDs. All mappings remain synthetic and execution stays unauthorized.

### v0.51 — NR mobility handover failure and radio-link recovery

[Ten additional mobility hypotheses](docs/evidence-calculation-v051.md) add 40 routes and 30 calculator IDs. Mobility: **160/240 (66.7%)**, 40/60 hypotheses; overall **943/3,671 (25.7%)**, 232/914 complete hypotheses and 634 distinct calculator IDs. Synthetic, read-only, with digest-pinned replays.

### v0.52 — NR mobility idle, inter-system and conditional mobility

[Ten additional mobility hypotheses](docs/evidence-calculation-v052.md) add 40 routes and 30 calculator IDs. Mobility: **200/240 (83.3%)**, 50/60 hypotheses; overall **983/3,671 (26.8%)**, 242/914 complete hypotheses and 664 distinct calculator IDs. Synthetic, read-only, with digest-pinned replays.

### v0.53 — NR mobility trajectory, steering and evidence quality (mobility complete)

[Ten additional mobility hypotheses](docs/evidence-calculation-v053.md) add 40 routes and 30 calculator IDs. Mobility: **240/240 (100.0%)**, 60/60 hypotheses; overall **1023/3,671 (27.9%)**, 252/914 complete hypotheses and 694 distinct calculator IDs. Synthetic, read-only, with digest-pinned replays.

### v0.54 — NR reliability initial access and RRC establishment

[Ten reliability hypotheses](docs/evidence-calculation-v054.md) add 40 routes and 31 calculator IDs. Reliability: **40/248 (16.1%)**, 10/62 hypotheses; overall **1,063/3,671 (29.0%)**, 262/914 complete hypotheses and 725 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.55 — NR reliability RRC context, paging and control-plane reachability

[Ten reliability hypotheses](docs/evidence-calculation-v055.md) add 40 routes and 30 calculator IDs. Reliability: **80/248 (32.3%)**, 20/62 hypotheses; overall **1,103/3,671 (30.0%)**, 272/914 complete hypotheses and 755 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.56 — NR reliability 5GS registration and NAS service access

[Ten reliability hypotheses](docs/evidence-calculation-v056.md) add 40 routes and 30 calculator IDs. Reliability: **120/248 (48.4%)**, 30/62 hypotheses; overall **1,143/3,671 (31.1%)**, 282/914 complete hypotheses and 785 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.57 — NR reliability PDU sessions, QoS flows and bearer establishment

[Ten reliability hypotheses](docs/evidence-calculation-v057.md) add 40 routes and 30 calculator IDs. Reliability: **160/248 (64.5%)**, 40/62 hypotheses; overall **1,183/3,671 (32.2%)**, 292/914 complete hypotheses and 815 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.58 — NR reliability retainability and shared signaling dependencies

[Ten reliability hypotheses](docs/evidence-calculation-v058.md) add 40 routes and 30 calculator IDs. Reliability: **200/248 (80.6%)**, 50/62 hypotheses; overall **1,223/3,671 (33.3%)**, 302/914 complete hypotheses and 845 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.59 — NR reliability chronic faults, alarm lifecycle and recovery intelligence

[Ten reliability hypotheses](docs/evidence-calculation-v059.md) add 40 routes and 30 calculator IDs. Reliability: **240/248 (96.8%)**, 60/62 hypotheses; overall **1,263/3,671 (34.4%)**, 312/914 complete hypotheses and 875 distinct calculator IDs. Qualified synthetic replays, read-only.

### v0.60 — NR reliability change regression and trace censoring (reliability complete)

[Final two reliability hypotheses](docs/evidence-calculation-v060.md) add 8 routes and 6 calculator IDs. Reliability: **248/248 (100%)**, 62/62 hypotheses, 187 calculator IDs; overall **1,271/3,671 (34.6%)**, 314/914 complete hypotheses and 881 distinct calculator IDs across six complete domains. Matched change/control comparisons are descriptive, not causal proof; explicitly reconciled missing endpoints are never observed failures. Synthetic, qualification-gated and read-only.

### v0.61 — NR HARQ DL block delivery, feedback and initial UL CRC

[10 additional hypotheses](docs/evidence-calculation-v061.md) add 40 required routes. HARQ: **40/224 (17.9%)**, 10/56 hypotheses; overall **1,311/3,671 (35.7%)**, 324/914 complete hypotheses and 912 distinct calculator IDs. Synthetic and read-only.

### v0.62 — NR HARQ UL transmission, retransmission and MCS adaptation

[10 additional hypotheses](docs/evidence-calculation-v062.md) add 40 required routes. HARQ: **80/224 (35.7%)**, 20/56 hypotheses; overall **1,351/3,671 (36.8%)**, 334/914 complete hypotheses and 942 distinct calculator IDs. Synthetic and read-only.

### v0.63 — NR HARQ RF, format, redundancy version and feedback opportunities

[10 additional hypotheses](docs/evidence-calculation-v063.md) add 40 required routes. HARQ: **120/224 (53.6%)**, 30/56 hypotheses; overall **1,391/3,671 (37.9%)**, 344/914 complete hypotheses and 972 distinct calculator IDs. Synthetic and read-only.

### v0.64 — NR HARQ HARQ timing, process pressure and RLC receive state

[10 additional hypotheses](docs/evidence-calculation-v064.md) add 40 required routes. HARQ: **160/224 (71.4%)**, 40/56 hypotheses; overall **1,431/3,671 (39.0%)**, 354/914 complete hypotheses and 1002 distinct calculator IDs. Synthetic and read-only.

### v0.65 — NR HARQ RLC, PDCP, radio-link and mobility recovery

[10 additional hypotheses](docs/evidence-calculation-v065.md) add 40 required routes. HARQ: **200/224 (89.3%)**, 50/56 hypotheses; overall **1,471/3,671 (40.1%)**, 364/914 complete hypotheses and 1032 distinct calculator IDs. Synthetic and read-only.

### v0.66 — NR HARQ Cohort normalization, trace integrity and prediction residuals (HARQ complete)

[6 additional hypotheses](docs/evidence-calculation-v066.md) add 24 required routes. HARQ: **224/224 (100.0%)**, 56/56 hypotheses; overall **1,495/3,671 (40.7%)**, 370/914 complete hypotheses and 1050 distinct calculator IDs. Synthetic and read-only.

### v0.67 — QoS Class identity, bearer mapping and GBR admission

[10 additional hypotheses](docs/evidence-calculation-v067.md) add 40 required routes. QoS: **40/216 (18.5%)**, 10/54 hypotheses; overall **1,535/3,671 (41.8%)**, 380/914 complete hypotheses and 1081 distinct calculator IDs. Synthetic and read-only.

### v0.68 — QoS Rate guarantees, resource policy and queue pressure

[10 additional hypotheses](docs/evidence-calculation-v068.md) add 40 required routes. QoS: **80/216 (37.0%)**, 20/54 hypotheses; overall **1,575/3,671 (42.9%)**, 390/914 complete hypotheses and 1111 distinct calculator IDs. Synthetic and read-only.

### v0.69 — QoS Shared radio resources, control progression and bearer lifecycle

[10 additional hypotheses](docs/evidence-calculation-v069.md) add 40 required routes. QoS: **120/216 (55.6%)**, 30/54 hypotheses; overall **1,615/3,671 (44.0%)**, 400/914 complete hypotheses and 1141 distinct calculator IDs. Synthetic and read-only.

### v0.70 — QoS Packet outcomes, mobility continuity and boundary-specific delay

[10 additional hypotheses](docs/evidence-calculation-v070.md) add 40 required routes. QoS: **160/216 (74.1%)**, 40/54 hypotheses; overall **1,655/3,671 (45.1%)**, 410/914 complete hypotheses and 1171 distinct calculator IDs. Synthetic and read-only.

### v0.71 — QoS UPF accounting, timing integrity, LTE cohorts and class normalization

[10 additional hypotheses](docs/evidence-calculation-v071.md) add 40 required routes. QoS: **200/216 (92.6%)**, 50/54 hypotheses; overall **1,695/3,671 (46.2%)**, 420/914 complete hypotheses and 1201 distinct calculator IDs. Synthetic and read-only.

### v0.72 — QoS PDB and denominator integrity (QoS route inventory complete)

[4 additional hypotheses](docs/evidence-calculation-v072.md) add 16 required routes. QoS: **216/216 (100.0%)**, 54/54 hypotheses; overall **1,711/3,671 (46.6%)**, 424/914 complete hypotheses and 1213 distinct calculator IDs. Synthetic and read-only.

### v0.73 — IMS voice Availability, registration and signaling

[10 additional hypotheses](docs/evidence-calculation-v073.md) add 40 required routes. IMS voice: **40/216 (18.5%)**, 10/54 hypotheses; overall **1,751/3,671 (47.7%)**, 434/914 complete hypotheses and 1244 distinct calculator IDs. Synthetic and read-only.

### v0.74 — IMS voice Call establishment and voice resource setup

[10 additional hypotheses](docs/evidence-calculation-v074.md) add 40 required routes. IMS voice: **80/216 (37.0%)**, 20/54 hypotheses; overall **1,791/3,671 (48.8%)**, 444/914 complete hypotheses and 1274 distinct calculator IDs. Synthetic and read-only.

### v0.75 — IMS voice QoS, radio service and media direction

[10 additional hypotheses](docs/evidence-calculation-v075.md) add 40 required routes. IMS voice: **120/216 (55.6%)**, 30/54 hypotheses; overall **1,831/3,671 (49.9%)**, 454/914 complete hypotheses and 1304 distinct calculator IDs. Synthetic and read-only.

### v0.76 — IMS voice Packet quality, receiver accounting and radio continuity

[10 additional hypotheses](docs/evidence-calculation-v076.md) add 40 required routes. IMS voice: **160/216 (74.1%)**, 40/54 hypotheses; overall **1,871/3,671 (51.0%)**, 464/914 complete hypotheses and 1334 distinct calculator IDs. Synthetic and read-only.

### v0.77 — IMS voice Fallback, call continuity and measurement integrity

[10 additional hypotheses](docs/evidence-calculation-v077.md) add 40 required routes. IMS voice: **200/216 (92.6%)**, 50/54 hypotheses; overall **1,911/3,671 (52.1%)**, 474/914 complete hypotheses and 1364 distinct calculator IDs. Synthetic and read-only.

### v0.78 — IMS voice Cohort, recurrence and cross-domain ambiguity (IMS route inventory complete)

[4 additional hypotheses](docs/evidence-calculation-v078.md) add 16 required routes. IMS voice: **216/216 (100.0%)**, 54/54 hypotheses; overall **1,927/3,671 (52.5%)**, 478/914 complete hypotheses and 1376 distinct calculator IDs. Synthetic and read-only.

### v0.79 — Fronthaul, F1, synchronization and shared links

[10 additional hypotheses](docs/evidence-calculation-v079.md) add 40 required routes. Transport/core: **40/264 (15.2%)**, 10/66 hypotheses; overall **1,967/3,671 (53.6%)**, 488/914 complete hypotheses and 1407 distinct calculator IDs. Synthetic and read-only.

### v0.80 — Transport queues, policy, loss and service quality

[10 additional hypotheses](docs/evidence-calculation-v080.md) add 40 required routes. Transport/core: **80/264 (30.3%)**, 20/66 hypotheses; overall **2,007/3,671 (54.7%)**, 498/914 complete hypotheses and 1437 distinct calculator IDs. Synthetic and read-only.

### v0.81 — Routing, OAM, failover and measurement integrity

[10 additional hypotheses](docs/evidence-calculation-v081.md) add 40 required routes. Transport/core: **120/264 (45.5%)**, 30/66 hypotheses; overall **2,047/3,671 (55.8%)**, 508/914 complete hypotheses and 1467 distinct calculator IDs. Synthetic and read-only.

### v0.82 — GTP-U tunnel lifecycle and segment paths

[10 additional hypotheses](docs/evidence-calculation-v082.md) add 40 required routes. Transport/core: **160/264 (60.6%)**, 40/66 hypotheses; overall **2,087/3,671 (56.9%)**, 518/914 complete hypotheses and 1497 distinct calculator IDs. Synthetic and read-only.

### v0.83 — UPF, PFCP and core service dependencies

[10 additional hypotheses](docs/evidence-calculation-v083.md) add 40 required routes. Transport/core: **200/264 (75.8%)**, 50/66 hypotheses; overall **2,127/3,671 (57.9%)**, 528/914 complete hypotheses and 1527 distinct calculator IDs. Synthetic and read-only.

### v0.84 — Network slicing and cross-domain service attribution

[10 additional hypotheses](docs/evidence-calculation-v084.md) add 40 required routes. Transport/core: **240/264 (90.9%)**, 60/66 hypotheses; overall **2,167/3,671 (59.0%)**, 538/914 complete hypotheses and 1557 distinct calculator IDs. Synthetic and read-only.

### v0.85 — DNS, application gateways and core stage/delay (transport/core inventory complete)

[6 additional hypotheses](docs/evidence-calculation-v085.md) add 24 required routes. Transport/core: **264/264 (100.0%)**, 66/66 hypotheses; overall **2,191/3,671 (59.7%)**, 544/914 complete hypotheses and 1575 distinct calculator IDs. Synthetic and read-only.

### v0.86 — NR multi-connectivity — eligibility and secondary-node addition

[10 additional hypotheses](docs/evidence-calculation-v086.md) add 40 required routes. NR multi-connectivity: **40/216 (18.5%)**, 10/54 hypotheses; overall **2,231/3,671 (60.8%)**, 554/914 complete hypotheses and 1606 distinct calculator IDs. Synthetic and read-only.

### v0.87 — NR multi-connectivity — SCG activation, failure and recovery

[10 additional hypotheses](docs/evidence-calculation-v087.md) add 40 required routes. NR multi-connectivity: **80/216 (37.0%)**, 20/54 hypotheses; overall **2,271/3,671 (61.9%)**, 564/914 complete hypotheses and 1636 distinct calculator IDs. Synthetic and read-only.

### v0.88 — NR multi-connectivity — carrier aggregation and SCell scheduling

[10 additional hypotheses](docs/evidence-calculation-v088.md) add 40 required routes. NR multi-connectivity: **120/216 (55.6%)**, 30/54 hypotheses; overall **2,311/3,671 (63.0%)**, 574/914 complete hypotheses and 1666 distinct calculator IDs. Synthetic and read-only.

### v0.89 — NR multi-connectivity — split bearer, PDCP and inter-node boundaries

[10 additional hypotheses](docs/evidence-calculation-v089.md) add 40 required routes. NR multi-connectivity: **160/216 (74.1%)**, 40/54 hypotheses; overall **2,351/3,671 (64.0%)**, 584/914 complete hypotheses and 1696 distinct calculator IDs. Synthetic and read-only.

### v0.90 — NR multi-connectivity — RF, UL power, efficiency and mode integrity

[10 additional hypotheses](docs/evidence-calculation-v090.md) add 40 required routes. NR multi-connectivity: **200/216 (92.6%)**, 50/54 hypotheses; overall **2,391/3,671 (65.1%)**, 594/914 complete hypotheses and 1726 distinct calculator IDs. Synthetic and read-only.

### v0.91 — NR multi-connectivity — SA selection, registration, sessions and SA/NSA cohorts (MC inventory complete)

[4 additional hypotheses](docs/evidence-calculation-v091.md) add 16 required routes. NR multi-connectivity: **216/216 (100.0%)**, 54/54 hypotheses; overall **2,407/3,671 (65.6%)**, 598/914 complete hypotheses and 1738 distinct calculator IDs. Synthetic and read-only.

### v0.92 — FWA qualification, location, material, geometry and capacity forecasts

[10 additional hypotheses](docs/evidence-calculation-v092.md) add 40 required routes. FWA: **40/288 (13.9%)**, 10/72 hypotheses; overall **2,447/3,671 (66.7%)**, 608/914 complete hypotheses and 1769 distinct calculator IDs. Synthetic and read-only.

### v0.93 — FWA propagation, RF, beam, CPE antenna and feature limitations

[10 additional hypotheses](docs/evidence-calculation-v093.md) add 40 required routes. FWA: **80/288 (27.8%)**, 20/72 hypotheses; overall **2,487/3,671 (67.7%)**, 618/914 complete hypotheses and 1799 distinct calculator IDs. Synthetic and read-only.

### v0.94 — FWA radio capacity, allocation, power, recovery and profile limits

[10 additional hypotheses](docs/evidence-calculation-v094.md) add 40 required routes. FWA: **120/288 (41.7%)**, 30/72 hypotheses; overall **2,527/3,671 (68.8%)**, 628/914 complete hypotheses and 1829 distinct calculator IDs. Synthetic and read-only.

### v0.95 — FWA home Wi-Fi, mesh, local queues, wired links and contention

[10 additional hypotheses](docs/evidence-calculation-v095.md) add 40 required routes. FWA: **160/288 (55.6%)**, 40/72 hypotheses; overall **2,567/3,671 (69.9%)**, 638/914 complete hypotheses and 1859 distinct calculator IDs. Synthetic and read-only.

### v0.96 — FWA gateway lifecycle, device processing, access and profile activation

[10 additional hypotheses](docs/evidence-calculation-v096.md) add 40 required routes. FWA: **200/288 (69.4%)**, 50/72 hypotheses; overall **2,607/3,671 (71.0%)**, 648/914 complete hypotheses and 1889 distinct calculator IDs. Synthetic and read-only.

### v0.97 — FWA transport, application, DNS, delay and measurement boundaries

[10 additional hypotheses](docs/evidence-calculation-v097.md) add 40 required routes. FWA: **240/288 (83.3%)**, 60/72 hypotheses; overall **2,647/3,671 (72.1%)**, 658/914 complete hypotheses and 1919 distinct calculator IDs. Synthetic and read-only.

### v0.98 — FWA chronic, silent, intermittent and shared-dependency experience

[10 additional hypotheses](docs/evidence-calculation-v098.md) add 40 required routes. FWA: **280/288 (97.2%)**, 70/72 hypotheses; overall **2,687/3,671 (73.2%)**, 668/914 complete hypotheses and 1949 distinct calculator IDs. Synthetic and read-only.

### v0.99 — FWA cohort denominators and seasonal mix (FWA route inventory complete)

[2 additional hypotheses](docs/evidence-calculation-v099.md) add 8 required routes. FWA: **288/288 (100.0%)**, 72/72 hypotheses; overall **2,695/3,671 (73.4%)**, 670/914 complete hypotheses and 1955 distinct calculator IDs. Synthetic and read-only.

### v0.100 — Spatial data quality and geometry

[10 additional hypotheses](docs/evidence-calculation-v100.md) add 40 required routes. Geospatial: **40/320 (12.5%)**, 10/80 hypotheses; overall **2,735/3,671 (74.5%)**, 680/914 complete hypotheses and 1986 distinct calculator IDs. Synthetic and read-only.

### v0.101 — Coverage and radio geography

[10 additional hypotheses](docs/evidence-calculation-v101.md) add 40 required routes. Geospatial: **80/320 (25.0%)**, 20/80 hypotheses; overall **2,775/3,671 (75.6%)**, 690/914 complete hypotheses and 2016 distinct calculator IDs. Synthetic and read-only.

### v0.102 — Serving footprints and spatial mobility

[10 additional hypotheses](docs/evidence-calculation-v102.md) add 40 required routes. Geospatial: **120/320 (37.5%)**, 30/80 hypotheses; overall **2,815/3,671 (76.7%)**, 700/914 complete hypotheses and 2046 distinct calculator IDs. Synthetic and read-only.

### v0.103 — Vertical context, venues and aggregate traffic

[10 additional hypotheses](docs/evidence-calculation-v103.md) add 40 required routes. Geospatial: **160/320 (50.0%)**, 40/80 hypotheses; overall **2,855/3,671 (77.8%)**, 710/914 complete hypotheses and 2076 distinct calculator IDs. Synthetic and read-only.

### v0.104 — Model versus measured residuals

[10 additional hypotheses](docs/evidence-calculation-v104.md) add 40 required routes. Geospatial: **200/320 (62.5%)**, 50/80 hypotheses; overall **2,895/3,671 (78.9%)**, 720/914 complete hypotheses and 2106 distinct calculator IDs. Synthetic and read-only.

### v0.105 — Spatial model validation and calibration

[10 additional hypotheses](docs/evidence-calculation-v105.md) add 40 required routes. Geospatial: **240/320 (75.0%)**, 60/80 hypotheses; overall **2,935/3,671 (80.0%)**, 730/914 complete hypotheses and 2136 distinct calculator IDs. Synthetic and read-only.

### v0.106 — Spatial statistics, sampling and privacy

[10 additional hypotheses](docs/evidence-calculation-v106.md) add 40 required routes. Geospatial: **280/320 (87.5%)**, 70/80 hypotheses; overall **2,975/3,671 (81.0%)**, 740/914 complete hypotheses and 2166 distinct calculator IDs. Synthetic and read-only.

### v0.107 — Exposure, dependency and temporal experience (geospatial route inventory complete)

[10 additional hypotheses](docs/evidence-calculation-v107.md) add 40 required routes. Geospatial: **320/320 (100.0%)**, 80/80 hypotheses; overall **3,015/3,671 (82.1%)**, 750/914 complete hypotheses and 2196 distinct calculator IDs. Synthetic and read-only.

### v0.108 — Temporal data quality, alignment and measurement integrity

[10 additional hypotheses](docs/evidence-calculation-v108.md) add 40 required routes. Temporal: **40/320 (12.5%)**, 10/80 hypotheses; overall **3,055/3,671 (83.2%)**, 760/914 complete hypotheses and 2228 distinct calculator IDs. Synthetic and read-only.

### v0.109 — Chronic and silent service degradation

[10 additional hypotheses](docs/evidence-calculation-v109.md) add 40 required routes. Temporal: **80/320 (25.0%)**, 20/80 hypotheses; overall **3,095/3,671 (84.3%)**, 770/914 complete hypotheses and 2258 distinct calculator IDs. Synthetic and read-only.

### v0.110 — Interruption, alarm lifecycle and recovery

[10 additional hypotheses](docs/evidence-calculation-v110.md) add 40 required routes. Temporal: **120/320 (37.5%)**, 30/80 hypotheses; overall **3,135/3,671 (85.4%)**, 780/914 complete hypotheses and 2289 distinct calculator IDs. Synthetic and read-only.

### v0.111 — Traffic, busy-hour capacity and calendar patterns

[10 additional hypotheses](docs/evidence-calculation-v111.md) add 40 required routes. Temporal: **160/320 (50.0%)**, 40/80 hypotheses; overall **3,175/3,671 (86.5%)**, 790/914 complete hypotheses and 2319 distinct calculator IDs. Synthetic and read-only.

### v0.112 — Cohort exposure and customer experience

[10 additional hypotheses](docs/evidence-calculation-v112.md) add 40 required routes. Temporal: **200/320 (62.5%)**, 50/80 hypotheses; overall **3,215/3,671 (87.6%)**, 800/914 complete hypotheses and 2350 distinct calculator IDs. Synthetic and read-only.

### v0.113 — Change assessment, counterfactuals and causal uncertainty

[10 additional hypotheses](docs/evidence-calculation-v113.md) add 40 required routes. Temporal: **240/320 (75.0%)**, 60/80 hypotheses; overall **3,255/3,671 (88.7%)**, 810/914 complete hypotheses and 2380 distinct calculator IDs. Synthetic and read-only.

### v0.114 — Forecasts, warning validation and time-held-out testing

[10 additional hypotheses](docs/evidence-calculation-v114.md) add 40 required routes. Temporal: **280/320 (87.5%)**, 70/80 hypotheses; overall **3,295/3,671 (89.8%)**, 820/914 complete hypotheses and 2411 distinct calculator IDs. Synthetic and read-only.

### v0.115 — Business context, priority sensitivity and outcome feedback (temporal route inventory complete)

[10 additional hypotheses](docs/evidence-calculation-v115.md) add 40 required routes. Temporal: **320/320 (100.0%)**, 80/80 hypotheses; overall **3,335/3,671 (90.8%)**, 830/914 complete hypotheses and 2441 distinct calculator IDs. Synthetic and read-only.

### v0.116 — Meter boundary, energy accounting and exposure denominators

[10 additional hypotheses](docs/evidence-calculation-v116.md) add 40 required routes. Site Energy & Investment: **40/192 (20.8%)**, 10/48 hypotheses; overall **3,375/3,671 (91.9%)**, 840/914 complete hypotheses and 2473 distinct calculator IDs. Synthetic and read-only.

### v0.117 — Energy intensity, equipment efficiency and auxiliary consumption

[10 additional hypotheses](docs/evidence-calculation-v117.md) add 40 required routes. Site Energy & Investment: **80/192 (41.7%)**, 20/48 hypotheses; overall **3,415/3,671 (93.0%)**, 850/914 complete hypotheses and 2507 distinct calculator IDs. Synthetic and read-only.

### v0.118 — Capacity, coverage value and resilience

[10 additional hypotheses](docs/evidence-calculation-v118.md) add 40 required routes. Site Energy & Investment: **120/192 (62.5%)**, 30/48 hypotheses; overall **3,455/3,671 (94.1%)**, 860/914 complete hypotheses and 2540 distinct calculator IDs. Synthetic and read-only.

### v0.119 — Energy-state review, rebound and scenario validation

[10 additional hypotheses](docs/evidence-calculation-v119.md) add 40 required routes. Site Energy & Investment: **160/192 (83.3%)**, 40/48 hypotheses; overall **3,495/3,671 (95.2%)**, 870/914 complete hypotheses and 2573 distinct calculator IDs. Synthetic and read-only.

### v0.120 — Investment comparability, constraints and outcome verification (site-energy route inventory complete)

[8 additional hypotheses](docs/evidence-calculation-v120.md) add 32 required routes. Site Energy & Investment: **192/192 (100.0%)**, 48/48 hypotheses; overall **3,527/3,671 (96.1%)**, 878/914 complete hypotheses and 2598 distinct calculator IDs. Synthetic and read-only.

### v0.121 — Trigger qualification, case identity and lifecycle

[10 additional hypotheses](docs/evidence-calculation-v121.md) add 40 required routes. Investigation: **40/144 (27.8%)**, 10/36 hypotheses; overall **3,567/3,671 (97.2%)**, 888/914 complete hypotheses and 2631 distinct calculator IDs. Synthetic and read-only.

### v0.122 — Evidence qualification, contradiction and candidate discrimination

[10 additional hypotheses](docs/evidence-calculation-v122.md) add 40 required routes. Investigation: **80/144 (55.6%)**, 20/36 hypotheses; overall **3,607/3,671 (98.3%)**, 898/914 complete hypotheses and 2663 distinct calculator IDs. Synthetic and read-only.

### v0.123 — Planning constraints, stopping and independent review

[10 additional hypotheses](docs/evidence-calculation-v123.md) add 40 required routes. Investigation: **120/144 (83.3%)**, 30/36 hypotheses; overall **3,647/3,671 (99.3%)**, 908/914 complete hypotheses and 2698 distinct calculator IDs. Synthetic and read-only.

### v0.124 — Feedback provenance, validation and version integrity (existing catalog route inventory complete)

[6 additional hypotheses](docs/evidence-calculation-v124.md) add 24 required routes. Investigation: **144/144 (100.0%)**, 36/36 hypotheses; overall **3,671/3,671 (100.0%)**, 914/914 complete hypotheses and 2717 distinct calculator IDs. Synthetic and read-only.
