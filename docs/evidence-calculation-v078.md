# v0.78 — IMS voice: Cohort, recurrence and cross-domain ambiguity (IMS route inventory complete)

Definition 0.51.0 adds 16 required routes (including separate historical stream definition where applicable). IMS voice: **216/216 (100.0%)**, 54/54 complete hypotheses. Corpus: **1,927/3,671 (52.5%)**, 478/914 complete hypotheses and 1376 distinct calculator IDs.

Device-specific matched cohort disparity, comparable-window recurring voice degradation, verified intentional media suppression, and explicit cross-domain join ambiguity. Missing or ambiguous evidence contributes to the join diagnostic, never to an inferred call failure. The 216-route inventory includes the two separately scoped original stream predicates; it does not merge stream and comparison assessments.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical media-one-way e2/e3 use a separate exact stream-scoped binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v078/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 78 --check
python scripts/build_voice_calculation.py --release 78 --expand positive --output /tmp/aiku-voice-78.json
aiku calculate-evidence --definition examples/evidence-calculation-v078/definition.json --snapshot examples/evidence-calculation-v078/positive.json --overlay examples/evidence-calculation-v078/overlay.json --request examples/evidence-calculation-v078/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
