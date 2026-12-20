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

## Current maturity

v0.2: adds an optional versioned catalog overlay with canonical parameter and metric registration, vendor/release identity mapping, typed relationship validation and deterministic graph traversal. The v0.1 pack, retrieval and conservative assessment remain unchanged. Examples still contain only two synthetic knowledge units; the catalog has three synthetic canonical parameters, nine metric entries, and 34 declared/projected relationships. Real vendor packs, semantic search, richer causal modeling, vendor signing, full conformance suites, OKF/MCP integrations and learning are future work. No production data or vendor intellectual property is included. Licensing is not yet specified.
