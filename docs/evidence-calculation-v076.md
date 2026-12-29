# v0.76 — IMS voice: Packet quality, receiver accounting and radio continuity

Definition 0.49.0 adds 40 required routes (including separate historical stream definition where applicable). IMS voice: **160/216 (74.1%)**, 40/54 complete hypotheses. Corpus: **1,871/3,671 (51.0%)**, 464/914 complete hypotheses and 1334 distinct calculator IDs.

RTP loss runs, interarrival jitter, playout discards, codec change, transcoding, counter artifacts, RF degradation, radio-link failure, handover interruption and path switch continuity. Known packet outcomes are partitioned; jitter and one-way timing are not interchangeable.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical media-one-way e2/e3 use a separate exact stream-scoped binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v076/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 76 --check
python scripts/build_voice_calculation.py --release 76 --expand positive --output /tmp/aiku-voice-76.json
aiku calculate-evidence --definition examples/evidence-calculation-v076/definition.json --snapshot examples/evidence-calculation-v076/positive.json --overlay examples/evidence-calculation-v076/overlay.json --request examples/evidence-calculation-v076/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
