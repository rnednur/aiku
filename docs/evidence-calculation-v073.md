# v0.73 — IMS voice: Availability, registration and signaling

Definition 0.46.0 adds 40 required routes (including separate historical stream definition where applicable). IMS voice: **40/216 (18.5%)**, 10/54 complete hypotheses. Corpus: **1,751/3,671 (47.7%)**, 434/914 complete hypotheses and 1244 distinct calculator IDs.

Voice-mode and entitlement mismatch, IMS connectivity, P-CSCF discovery, registration progression, authentication completion, final registration rejection, refresh loss, signaling transport delay and INVITE delivery.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical stream-scoped media-one-way e2/e3 will retain their original routes when added.

[Machine-readable coverage](../examples/evidence-calculation-v073/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 73 --check
python scripts/build_voice_calculation.py --release 73 --expand positive --output /tmp/aiku-voice-73.json
aiku calculate-evidence --definition examples/evidence-calculation-v073/definition.json --snapshot examples/evidence-calculation-v073/positive.json --overlay examples/evidence-calculation-v073/overlay.json --request examples/evidence-calculation-v073/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
