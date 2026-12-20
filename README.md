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
python -m unittest discover -s tests -v
```

## Design

| Layer | Responsibility |
|---|---|
| Pack manifest | Provenance, schema/pack versions, vendor/product compatibility, unit inventory |
| Knowledge unit | Symptom fingerprint, hypotheses, evidence, parameter dependencies, interventions, contraindications, safety and rollback |
| Retrieval | Deterministic fingerprint scoring and applicability filtering; evidence-aware search results are candidates, not causal conclusions |
| Assessment | Tri-state evidence checks; unknown or failed gates prevent recommendation eligibility |
| Operator harness | Supplies trusted observations and applies its own authorization, business-impact policies and execution guardrails; not implemented here |

- [Specification draft](docs/specification.md)
- [Architecture & roadmap](docs/architecture.md)
- [Manifest schema](src/aiku/schemas/pack.schema.json)
- [Knowledge-unit schema](src/aiku/schemas/unit.schema.json)
- [Observation schema](src/aiku/schemas/observation.schema.json)

The examples are synthetic: interference and congestion can both create throughput degradation. Retrieval can surface both competing hypotheses; only evidence-supported, compatible candidates with satisfied prerequisites become *eligible for operator review*. Nothing executes changes.

## Current maturity

v0.1: declarative YAML, JSON Schema validation, cross-record checks, deterministic retrieval, conservative assessment and automated tests. Semantic search, richer causal modeling, vendor signing, conformance suites, OKF/MCP integrations and learning are future work. No production data or vendor intellectual property is included. Licensing is not yet specified.
