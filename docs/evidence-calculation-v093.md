# v0.93 — FWA propagation, RF, beam, CPE antenna and feature limitations

Definition 0.66.0, 40 newly implemented required routes. FWA: **80/288 (27.8%)**, 20/72 hypotheses; overall **2,487/3,671 (67.7%)**, 618/914 complete hypotheses and 1799 distinct calculator IDs.

New mechanisms:

- `fwa.exp.fr2-blockage-gap`
- `fwa.exp.vegetation-seasonal-loss`
- `fwa.exp.rain-attenuation-gap`
- `fwa.exp.radio-coverage-gap`
- `fwa.exp.radio-interference-gap`
- `fwa.exp.beam-instability`
- `fwa.exp.cpe-placement-gap`
- `fwa.exp.cpe-antenna-chain-gap`
- `fwa.exp.cpe-rank-limited`
- `fwa.exp.feature-negotiation-gap`


Comparison calculators use source-owned typed inputs, independently qualified observations and corroboration, known alternative explanations, exact cohort and sample identities, and explicit current/baseline comparisons. Mechanisms include observed state/event predicates, resource fractions, matched dBm differences (never summed logarithmic powers), rate or delay deltas, interval calibration, unique payload accounting, and cohort comparisons as applicable. The 5 dB RF-drop criterion and all other synthetic thresholds are illustrative, not operator policy. Unknown, impossible, conflicted or inapplicable evidence stays unknown; an observed confounder refutes the discriminator.

NR represents dual-compatible units in the synthetic fixtures; LTE-specific vendor mappings and validation are not claimed. Larger snapshots regenerate from digest-pinned manifests. Positive DL and UL scenarios preserve direction applicability; the UL-only starvation/power and DL-only starvation predicates stay unknown in the opposite direction, not refuted. Independent synthetic positives are not simultaneous network failures. No live measurements, subscriber identities, payloads, network changes, or vendor mapping.

The historical qualification-calibration predicates e2/e3 remain separately scoped (0.65.1) to exact premise/gateway/candidate cell/path/session/direction observations. A measured outcome outside the applicable forecast interval is assessed only after validating installation, geometry, actual serving association, applied assumptions, and observed scope. This is calibration evidence, not causal proof.

[Machine-readable coverage](../examples/evidence-calculation-v093/coverage-summary.json) reflects only exact synthetic calculated routes.

```sh
python scripts/build_fwa_calculation.py --release 93 --check
python scripts/build_fwa_calculation.py --release 93 --expand positive --output /tmp/aiku-fwa-93-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v093/definition.json --snapshot /tmp/aiku-fwa-93-dl-snapshot.json --overlay examples/evidence-calculation-v093/overlay.json --request examples/evidence-calculation-v093/request-dl.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_fwa_calculation.py --release 93 --expand positive-ul --output /tmp/aiku-fwa-93-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v093/definition.json --snapshot /tmp/aiku-fwa-93-ul-snapshot.json --overlay examples/evidence-calculation-v093/overlay.json --request examples/evidence-calculation-v093/request-ul.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v093/definition-qualification.json --snapshot examples/evidence-calculation-v093/positive-qualification.json --overlay examples/evidence-calculation-v093/overlay-qualification.json --request examples/evidence-calculation-v093/request-dl-qualification.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
```
