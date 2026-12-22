# Reusable RAN logical evidence expansion (v0.23)

AIKU separates engineering hypotheses from evidence-source contracts, vendor definitions, data mapping and execution. This release expands the draft logical layer, not the corpus of engineering hypotheses. All artifacts are synthetic. No vendor or operator data, query strings, access credentials, network changes or source execution are included.

## Coverage

| Pack | Units | Required predicates | Pinned predicates |
|---|---:|---:|---:|
| NR downlink throughput | 34 | 140 | 140 |
| NR uplink throughput | 48 | 203 | 203 |
| NR RF coverage | 62 | 248 | 248 |
| New total | 144 | 591 | 591 |

Across all packs, 715 of 3,671 required predicates have exact pinned logical routes (19.5%, previously 124 of 3,671). 184 of 914 units have at least one pinned required predicate; 166 have all required predicates pinned. See the [complete per-pack report](../examples/coverage/logical-v0.23.json). A route is not an observed value, evaluated assertion, physical data mapping, executable recipe or evidence of operational readiness. Remaining prerequisites may differ by operator, vendor, product and release.

## Authoring approach

- [Hand-curated source assignments](../examples/ran-binding-authoring/plan.yaml) map each exact unit revision and ordered evidence predicate to explicit source families; each symptom has its own source requirements.
- [Source definitions](../examples/ran-binding-authoring/sources.yaml) define 31 reusable normalized comparison-source families such as demand, grants and utilization, HARQ, RF, transmit power, mobility, protocol delivery, interference, spatial context and transport.
- [Catalog v0.9.0](../examples/capabilities/telecom-v0.9.yaml) extends v0.8.0 without modifying existing definitions: 31 new sources, 31 primitive read contracts, 239 composite assertion contracts and 365 new distinct composite output definitions. Exact source grouping plus direction allows reuse; distinct predicate semantics are not collapsed into one flag.
- The three separately versioned evidence overlays pin the catalog, capability, output, source references and shared logical recipe family for every predicate. A shared recipe identity is a logical contract, not a runnable implementation.
- The [source profile library](../examples/source-profiles/ran-v0.23.yaml) contains a typed, digest-pinned requirement profile per new source; use only the profiles required by the targeted route in the discovery request. Profiles require explicit semantic annotations and retain aggregation, type, unit, time and grain checks.

## Qualified comparison boundary

All new sources describe **normalized comparison views**, not assumed physical raw tables. The common grain requires exact anchor, eligible cohort, area, frequency scope, measurement context, current interval, baseline identity and interval, and direction. Tokens must be explicitly resolved; not-applicable dimensions require defined semantics rather than arbitrary placeholder values. Views must establish uniqueness and temporal boundaries before any declaration of alignment. A declared metadata join is not proof of uniqueness, sampling compatibility or data quality. Record groups are typed envelopes, not assertions that every raw record has been measured. For data-side implementations, each group needs a reviewed field-level definition and lineage; opaque nested payloads require semantic validation beyond the metadata shape.

The direction is part of the exact route family and scope. Implementations must qualify actual DL, UL or RF context and confirm that cross-direction/context inputs have the intended meaning; metadata matching alone does not check row values or enforce direction of an executed recipe.

## Private enrichment workflow

1. Select a hypothesis and exact evidence predicate; inspect the overlay and capability contract to identify needed sources and comparison grain.
2. Use vendor documentation and local dictionary metadata to identify candidate native definitions. Keep all proprietary inputs, mappings and output files private and outside Git.
3. Author reviewed normalized source profiles/views from the native definitions, including data boundaries, units, denominator, aggregation, reference measurements and release constraints. Never assume that a field name proves semantics.
4. Use the [v0.22 discovery workflow](source-discovery.md) with exact required profiles, exported normalized-view metadata and declared exact-grain relationships. Conflicts, missing inputs or unresolved joins stay unknown.
5. Review candidate mappings, qualify actual observations through a separately authorized adapter, and test independent predicate computation using the [draft recipe contract](../examples/recipes/ran-comparison-v023.md). Metadata discovery does not implement view transformations, collect records, test data quality or execute recipes.

## Reproduce and validate

After installing the package:

```sh
python scripts/build_ran_evidence_v023.py --check
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.9.yaml
aiku evidence-coverage --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
python -m unittest discover -s tests -v
```

The authoring compiler refuses a mismatched pack revision or changed evidence inventory and checks schema validity. Regenerate only after reviewing the authoring plan. The tests cover prior catalog immutability, complete exact pins, independent output semantics, source profile digests and synthetic exact-grain metadata discovery; a missing declared cross-source join fails closed.

Next expansion candidates: mobility, capacity, reliability and HARQ reliability. These packs remain outside this release's new RAN binding scope.
