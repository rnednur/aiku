# IMS voice, FWA, geospatial and site-energy evidence (v0.26)

This additive release extends the [v0.25 comparison approach](ran-evidence-v025.md). All examples are synthetic, declarative, and review-only. No proprietary definitions, actual records, physical source mappings, query execution, operational approval or network changes are included.

| Pack | Version | Units | Required predicates | Old pins retained | New pins |
|---|---|---:|---:|---:|---:|
| IMS voice | 0.11.0 | 54 | 216 | 2 | 214 |
| FWA experience | 0.14.0 | 72 | 288 | 6 | 282 |
| Geospatial intelligence | 0.15.0 | 80 | 320 | 8 | 312 |
| Site energy and investment | 0.18.0 | 48 | 192 | 48 | 144 |
| Total | | 254 | 1,016 | 64 | 952 |

Across the unchanged 914-unit, 3,671-predicate corpus, 3,259 predicates have pinned routes (88.8% versus 62.8% at v0.25), 814 units have at least one and 808 units are fully bound (including the twelve units already fully bound before this release). Logical coverage does not establish physical data readiness, implemented calculations or production validation.

## Historical pins

The [authoring plan](../examples/ran-binding-authoring/plan-v026.yaml) reserves exact original pins with explicit null evidence groups. The two media-one-way routes, six FWA routes (busy hour, home Wi-Fi, qualification calibration), eight geospatial routes (corridor, dead zone, residual cluster, outage exposure), and all four predicates of each of twelve pre-existing site-energy units retain their original overlay, catalog, capability, recipe and scope. For the site-energy units the compiler additionally supports explicit per-unit symptom reservations; invalid or unused reservations and duplicate predicates are rejected. Historical scope must not be substituted with normalized comparison scope.

## New specialized normalized source families

| Source | Qualified logical evidence |
|---|---|
| ims | Scoped registration, SIP transaction/dialog stages, entitlement, offer/answer |
| voicequal | Directional RTP/RTCP accounting, jitter buffer, codec/DTX, estimator calibration |
| fwa | Aggregate installation, gateway state and effective service boundary |
| wifi | Local WLAN association, airtime, link, mesh and backhaul outcomes |
| fwaqual | Qualification model, feasible candidates and headroom |
| geoqual | Coordinate reference, grid/corridor membership, spatial support, assignment uncertainty |
| geom | Building, terrain, material, vegetation and weather-sensitive propagation context |
| exposure | Privacy-qualified aggregate eligible populations, deduplication and exposure |
| energy | Meter intervals, hierarchy, flow direction, aligned energy accounting |
| powerstate | Actual resource availability, sleep/wake, storage and environmental state |
| investment | Abstract approved scenario, scope, cost/benefit lineage and observed outcome |

The [v0.12 catalog](../examples/capabilities/telecom-v0.12.yaml) contains 144 source contracts and 1,841 capabilities, including 11 new primitives and 487 new composite contracts with 714 new independent output definitions. The [v0.4 library](../examples/source-profiles/ran-v0.26.yaml) contains 70 normalized comparison profiles (59 unchanged and 11 added). Fifty existing comparison families are reused. The four [recipe identities](../examples/recipes/ran-comparison-v026.md) are declarative, not executable. All fields are typed record-group envelopes, not validated native counters, raw schema or interoperability guarantees.

## Distinctions to retain

- IMS: registration and transaction success are not media success. Match actual direction, negotiated mode and endpoint boundary, and separate codec/estimator differences from network impairment. Missing capture is not a failed message.
- FWA: isolate cellular, WAN, gateway, Wi-Fi and external endpoints. Qualified forecasts are not installed outcomes. Distinguish eligible demand from connected clients, and actual local goodput from nominal PHY rate.
- Spatial: preserve coordinate/reference version, geometry vintage, support, uncertainty, eligible exposure, overlap weights and aggregation grain. Suppression is unknown, not zero. A residual on a map is not evidence of causation; evaluate independent spatial/temporal holdouts.
- Energy: reconcile import/export, power vs energy, meter hierarchy and interval validity before calculating intensity. Match unique traffic and eligible user denominators, protected coverage, service outcomes and nonoverlapping asset scope. Energy savings and investment ranking are scenario-sensitive, not authorization to change resources.

## Verification

```sh
python scripts/build_ran_evidence_v026.py --check
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.12.yaml
aiku evidence-coverage --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
python -m unittest discover -s tests -v
```

The existing discovery fixture remains deliberately incomplete: the IMS caller-cancel symptom now has a logical route but no supplied metadata requirement profile, while a temporal aggregation-window target remains unbound. Existing reviewed SCG routes are unchanged. New tests exercise the four packs, old bindings, generator reproducibility and conservative exact-grain metadata discovery.

The next logical frontier is temporal intelligence and investigation intelligence. Actual vendor and operator mappings require approved documentation, scoped definitions, source metadata and independently validated calculation semantics.
