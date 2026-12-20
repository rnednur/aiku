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

## Milestones

1. **v0.1 foundation**: draft pack/observation/unit schemas, synthetic competing RAN hypotheses, deterministic retrieval, conservative evidence evaluation, tests.
2. **v0.2 foundation** (implemented): optional canonical parameter and metric catalog, typed graph traversal over dependencies and hypotheses, release-compatible identity mappings, documented taxonomy and conformance fixtures. Full vendor translation, provenance verification/signing, federation and spec revision protocol remain future work.
3. **v0.3 public knowledge corpus** (implemented): public-source research profile, 34 draft DL throughput hypotheses, source/metric registry and fail-closed retrieval. **Next agent integration**: full-text and semantic retrieval alongside fingerprint matching, evidence request interface, OKF bundle adapter, MCP discovery, audit records keyed to pack and unit revisions. Benchmark on 50–100 reviewed units vs full-context and retrieval-based approaches.
4. **v0.4 governance and learning**: versioned operator-policy integration, impact estimates and simulation hooks, validation feedback, engineer-reviewed revisions, uncertainty calibration. No automated network changes until independently governed and validated.

## Success measures

Schema conformance, compatibility selection accuracy, recall@K of relevant hypotheses, correct rejection of incomplete/stale evidence, calibration of confidence against validated cases, trace completeness, and quality of human-reviewed recommendations. The synthetic MVP is not evidence of accuracy in production.
