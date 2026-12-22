# Multiconnectivity, QoS/latency and transport/core logical evidence (v0.25)

AIKU v0.25 extends the [v0.23](ran-evidence-expansion.md) and [v0.24](ran-evidence-v024.md) logical evidence approach into cross-domain service and path investigations. All public artifacts are synthetic, declarative and review-only. No proprietary definition, internal schema, actual record, live probe, data query, operational policy or execution is included.

## Scope

| Pack | Version | Units | Required predicates | Old pins retained | New pins |
|---|---|---:|---:|---:|---:|
| NR multiconnectivity | 0.10.0 | 54 | 216 | 2 | 214 |
| QoS and latency | 0.12.0 | 54 | 216 | 2 | 214 |
| Transport and core | 0.13.0 | 66 | 264 | 4 | 260 |
| Total | | 174 | 696 | 8 | 688 |

Across the unchanged corpus (914 units, 3,671 required predicates), 2,307 predicates now have exact pinned logical routes (62.8%, up from 44.1%), 580 units have one or more pinned predicates, and 566 units are fully logically bound. The remaining 1,364 required predicates have no pinned route. See the [current per-pack coverage report](../examples/coverage/logical-v0.25.json).

An exact logical route links one required predicate to its specific metric, capability, recipe identifier, source contracts and scope. It is not a verified physical mapping, available data, implemented calculation, proof of causation or production readiness.

## Preserve the historical routes

These predicates keep their exact **original** overlays, catalogs, scope, capabilities and recipe pins; v0.25 does not replace them with comparison-grain routes:

| Unit | Predicates | Original catalog |
|---|---|---|
| nr.mc.scg-active-no-data | e2, e3 | 0.1.0 |
| qos.lat.pdb-exceedance | e2, e3 | 0.2.0 |
| net.path.transport-boundary-loss | e2, e3 | 0.3.0 |
| net.path.upf-forwarding-gap | e2, e3 | 0.3.0 |

The [curated plan](../examples/ran-binding-authoring/plan-v025.yaml) uses explicit `null` placeholders for the eight preserved routes. The compiler resolves each historical overlay against its exact catalog, checks immutable definitions in the base, and rejects missing or conflicting reservations. All new routes are in additive overlays. The corpus-wide coverage audit rejects duplicate pinned predicates.

A unit can therefore have different scope requirements for different predicates. Do not assume that a historical session/path-specific recipe and a new normalized comparison-grain recipe are interchangeable or automatically joinable. Evaluate each route at its pinned scope, qualify any coordinate/time/cohort transformations separately, and retain unknown results when alignment cannot be established.

## Additional source families

The [v0.11.0 capability catalog](../examples/capabilities/telecom-v0.11.yaml) preserves all earlier sources and capabilities, reuses 41 of the existing 45 normalized comparison families, and adds [14 specialized families](../examples/ran-binding-authoring/sources-v025.yaml):

| Family | Evidence requirement |
|---|---|
| mclink | Effective architecture, cell group/carrier states, bearer-to-leg and scheduling relation |
| qclass | Effective EPS bearer/QCI or 5GS QFI/5QI mapping, profile, policy and applied treatment |
| pkt | Unique matched packet lineage, boundary delay and delivery/deadline accounting |
| queue | Actual queue arrival, departure, residence, discard and traffic conditioning |
| iface | Qualified interface/peer/link state, counters and scoped continuity observations |
| route | Historical directional forwarding, members, failover, path constraints |
| tunnel | Scoped GTP-U context and path-switch/release/marker/forwarding outcomes |
| upf | PFCP context, actual applied forwarding rules, local processing and disposition |
| fronthaul | Applicable split, message/sequence, receive-window and processing evidence |
| dns | Existing authorized resolver/client transaction outcomes and timing |
| appgw | Qualified gateway/upstream stages and boundary outcomes |
| slice | Actual slice selection/membership, policy and shared resource context |
| timing | Timing reference, receiver synchronization and holdover quality |
| media | Qualified media/service mapping, active exposure and continuity outcomes |

Catalog totals are 133 sources and 1,343 capabilities, including 14 new primitives and 425 new composite contracts with 517 distinct observation output definitions. The [v0.3.0 profile library](../examples/source-profiles/ran-v0.25.yaml) contains 59 normalized source profiles, preserves 45 prior rows and adds exactly 14. Three new shared draft [recipe identities](../examples/recipes/ran-comparison-v025.md) group contracts by domain and qualified source family; no predicate is implied by another.

The common 11-field normalized comparison grain is not a raw packet/session schema. A private implementation must qualify scopes, identities, actual path, temporal ordering, direction, uniqueness, sampling and approved semantics before aggregation, retain uncertainty and coverage, and independently validate derivations. The record groups are typed envelopes, not field-level interoperability or executable calculations.

## Representative distinctions

- SCell configuration, dormancy, activation, eligible grants and delivered unique traffic are different states; a configured SCG does not prove a receiving bearer or useful data.
- QFI is session-scoped; a class label alone does not establish applied treatment or a guarantee. Validate actual profile scope and boundary before comparing delay with PDB.
- A delayed or unconfirmed packet is not automatically lost. One-way timing requires qualified clock alignment; RTT and averaged percentiles cannot substitute for one-way or mergeable tail measurements.
- A missing UPF egress observation is not proof of a forwarding fault. Establish actual ingress/egress population, scope, path changes, coverage and applied gate/meter disposition.
- A BFD/echo/OAM or telemetry defect does not alone prove customer impact. Independently associate the actual directional path, eligible traffic and observed service.
- Slice membership and effective policy limits must be independently established; shared infrastructure pressure does not establish slice-specific isolation or a policy fault.

## Validation and metadata discovery

After installing the package:

```sh
python scripts/build_ran_evidence_v023.py --check
python scripts/build_ran_evidence_v024.py --check
python scripts/build_ran_evidence_v025.py --check
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.11.yaml
aiku evidence-coverage --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
python -m unittest discover -s tests -v
```

The earlier [metadata discovery pilot](source-discovery.md) continues to review the two original SCG routes. It now supplies the two newly pinned SCG routes but intentionally omits their new normalized source profiles from the request: both remain missing-source-candidate cases, not data-availability claims. An unbound IMS predicate illustrates missing logical routes. The energy target still lacks requirements. All inventory and vendor fixture values remain invented. The new tests verify complete coverage, preservation of old catalog/scope pins, independent outputs, exact source groups and synthetic metadata discovery in all three domains with incomplete joins rejected.

Future logical coverage includes IMS voice, FWA, geospatial, energy and temporal/investigation knowledge. Private vendor documentation and approved internal metadata are necessary for actual definitions and data mappings, not for further logical authoring.
