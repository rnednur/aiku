# v0.75 — IMS voice: QoS, radio service and media direction

Definition 0.48.0 adds 40 required routes (including separate historical stream definition where applicable). IMS voice: **120/216 (55.6%)**, 30/54 complete hypotheses. Corpus: **1,831/3,671 (49.9%)**, 454/914 complete hypotheses and 1304 distinct calculator IDs.

Voice bearer or flow mapping, admission rejection, scheduler wait, radio recovery delay, VoLTE/VoNR release, profile enforcement, missing media, one-way and direction mismatch. The historical stream-scoped calculation consumes direction-specific generation, independent receiver outcomes and boundary metadata; it localizes a missing direction only, without asserting a reverse stream result from the same scope.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical media-one-way e2/e3 use a separate exact stream-scoped binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v075/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 75 --check
python scripts/build_voice_calculation.py --release 75 --expand positive --output /tmp/aiku-voice-75.json
aiku calculate-evidence --definition examples/evidence-calculation-v075/definition.json --snapshot examples/evidence-calculation-v075/positive.json --overlay examples/evidence-calculation-v075/overlay.json --request examples/evidence-calculation-v075/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```

The historical definition 0.48.1 retains telecom-v0.1 and exact session+stream+direction scope. Its 12 cases include expected direction, normal delivery, intentional hold/mute/DTX, early media, absent generation, missing source, unresolved outcome and before/after-boundary gap. The e2/e3 replay does not itself fully support the four-predicate hypothesis; no cross-scope decision is merged.
