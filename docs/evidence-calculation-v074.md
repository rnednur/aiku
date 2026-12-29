# v0.74 — IMS voice: Call establishment and voice resource setup

Definition 0.47.0 adds 40 required routes (including separate historical stream definition where applicable). IMS voice: **80/216 (37.0%)**, 20/54 complete hypotheses. Corpus: **1,791/3,671 (48.8%)**, 444/914 complete hypotheses and 1274 distinct calculator IDs.

Explicit invite rejection, confirmed timeout, terminating reachability, provisional progress, preconditions, dialog ACK, caller cancellation, codec negotiation and separately scoped VoLTE bearer and VoNR flow setup.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical stream-scoped media-one-way e2/e3 will retain their original routes when added.

[Machine-readable coverage](../examples/evidence-calculation-v074/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 74 --check
python scripts/build_voice_calculation.py --release 74 --expand positive --output /tmp/aiku-voice-74.json
aiku calculate-evidence --definition examples/evidence-calculation-v074/definition.json --snapshot examples/evidence-calculation-v074/positive.json --overlay examples/evidence-calculation-v074/overlay.json --request examples/evidence-calculation-v074/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
