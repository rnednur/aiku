# Architecture & development plan

```mermaid
flowchart LR
  V[Vendor / engineering publisher] --> P[Versioned AIKU pack]
  P --> C[Schema and conformance checks]
  C --> R[Compatibility and retrieval]
  O[Operator observation and topology] --> R
  R --> E[Discriminating evidence assessment]
  O --> E
  E --> H[OKF / agent harness review]
  B[Operator policy and business context] --> H
  H --> G[Governed action gateway - external]
  G --> L[Outcome / validation trace - future]
  L --> V
```

## Boundary with OKF

AIKU is the portable, structured engineering knowledge contract. OKF is an operator-side harness and bundle lifecycle: it discovers knowledge, gathers evidence using authorized connectors, records execution trajectories and routes recommendations to policy controls. Keep Markdown rationale alongside machine-readable AIKU rules in OKF recipes, rather than conflating knowledge with agent instructions. A future adapter should expose `validate`, `search`, `assess` and `get_unit` via typed APIs/MCP without placing executable commands inside vendor knowledge packs.

## Experimental evidence-binding overlay (v0.10)

See the [evidence plan and OKF integration design](evidence-bindings.md). The synthetic MVP resolves exact-version evidence-to-recipe bindings and reports missing evidence without collector execution, data access, or any authorization. A real harness would independently resolve and authorize capabilities, bind query semantics and collection scope, preserve provenance, and submit new normalized observations for assessment.

## Reusable data capability metadata (v0.11)

The [catalog design](data-capabilities.md) separates primitive logical reads and composite evidence contracts. Exact version references, dependencies and scope/metric declarations are verified in synthetic evidence planning, not executed. The operator harness provides actual source mappings, typed results, authorization, query lineage and reviewed evidence transforms.

## Milestones

1. **v0.1 foundation**: draft pack/observation/unit schemas, synthetic competing RAN hypotheses, deterministic retrieval, conservative evidence evaluation, tests.
2. **v0.2 foundation** (implemented): optional canonical parameter and metric catalog, typed graph traversal over dependencies and hypotheses, release-compatible identity mappings, documented taxonomy and conformance fixtures. Full vendor translation, provenance verification/signing, federation and spec revision protocol remain future work.
3. **v0.3 public knowledge corpus** (implemented): public-source research profile, 34 draft DL throughput hypotheses, source/metric registry and fail-closed retrieval. **Next agent integration**: full-text and semantic retrieval alongside fingerprint matching, evidence request interface, OKF bundle adapter, MCP discovery, audit records keyed to pack and unit revisions. Benchmark on 50–100 reviewed units vs full-context and retrieval-based approaches.
4. **v0.4 governance and learning**: versioned operator-policy integration, impact estimates and simulation hooks, validation feedback, engineer-reviewed revisions, uncertainty calibration. No automated network changes until independently governed and validated.

## Success measures

Schema conformance, compatibility selection accuracy, recall@K of relevant hypotheses, correct rejection of incomplete/stale evidence, calibration of confidence against validated cases, trace completeness, and quality of human-reviewed recommendations. The synthetic MVP is not evidence of accuracy in production.
