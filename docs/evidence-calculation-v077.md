# v0.77 — IMS voice: Fallback, call continuity and measurement integrity

Definition 0.50.0 adds 40 required routes (including separate historical stream definition where applicable). IMS voice: **200/216 (92.6%)**, 50/54 complete hypotheses. Corpus: **1,911/3,671 (52.1%)**, 474/914 complete hypotheses and 1364 distinct calculator IDs.

EPS fallback as intended mode versus failed fallback, SRVCC, SIP midcall modifications, abnormal ends, segment packet loss, one-way delay, MOS model bias, denominator reconciliation and two-stratum setup-delay weighting. Reconstructed delay uses qualified millisecond sums and independent common-support sample counts; real within-stratum degradation refutes the mix-only explanation.

Every predicate consumes exact catalog-pinned logical sources and independently qualified observations, matched context and unique pseudonymous sample identity. Missing, conflicting and impossible observations remain unknown. Dual-compatible units have one NR representative; LTE-only routes have a separate LTE overlay. The positive batch supplies independent engineered observation populations for each hypothesis, not a claim that all mechanisms co-occur in one call or cause one another. Normal, missing-source and alternative direction batches and mutation tests qualify the contract. No subscriber identifiers, media content, live probes, network operations, vendor mapping or production validation. Synthetic thresholds are illustrative.

The historical media-one-way e2/e3 use a separate exact stream-scoped binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v077/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_voice_calculation.py --release 77 --check
python scripts/build_voice_calculation.py --release 77 --expand positive --output /tmp/aiku-voice-77.json
aiku calculate-evidence --definition examples/evidence-calculation-v077/definition.json --snapshot examples/evidence-calculation-v077/positive.json --overlay examples/evidence-calculation-v077/overlay.json --request examples/evidence-calculation-v077/request-dl.json --pack knowledge/packs/ims-voice --bindings examples/evidence-bindings/ims-voice-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
