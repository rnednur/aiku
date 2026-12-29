# v0.99 — FWA cohort denominators and seasonal mix (FWA route inventory complete)

Definition 0.72.0, 8 newly implemented required routes. FWA: **288/288 (100.0%)**, 72/72 hypotheses; overall **2,695/3,671 (73.4%)**, 670/914 complete hypotheses and 1955 distinct calculator IDs.

New mechanisms:

- `fwa.exp.cohort-denominator-gap`
- `fwa.exp.seasonal-cohort-shift`


Comparison calculators use source-owned typed inputs, independently qualified observations and corroboration, known alternative explanations, exact cohort and sample identities, and explicit current/baseline comparisons. Mechanisms include observed state/event predicates, resource fractions, matched dBm differences (never summed logarithmic powers), rate or delay deltas, interval calibration, unique payload accounting, and cohort comparisons as applicable. The 5 dB RF-drop criterion and all other synthetic thresholds are illustrative, not operator policy. Unknown, impossible, conflicted or inapplicable evidence stays unknown; an observed confounder refutes the discriminator.

NR represents dual-compatible units in the synthetic fixtures; LTE-specific vendor mappings and validation are not claimed. Larger snapshots regenerate from digest-pinned manifests. Positive DL and UL scenarios preserve direction applicability; the UL-only starvation/power and DL-only starvation predicates stay unknown in the opposite direction, not refuted. Independent synthetic positives are not simultaneous network failures. No live measurements, subscriber identities, payloads, network changes, or vendor mapping.

The historical qualification-calibration predicates e2/e3 remain separately scoped (0.65.1) to exact premise/gateway/candidate cell/path/session/direction observations. A measured outcome outside the applicable forecast interval is assessed only after validating installation, geometry, actual serving association, applied assumptions, and observed scope. This is calibration evidence, not causal proof.

Busy-hour e2/e3 (0.67.1) use the original exact premise/gateway/cell/session/path scope, resource usage/usable capacity, grant and unique radio delivery, and active demand; policy, local device, RF, transport, or core explanations exclude the candidate.

Home Wi-Fi e2/e3 (0.68.1) use exact historical scope, independent eligible local and WAN test denominators and link observations. WAN deficit or other local/nonlocal limitations are treated as confounders, not inferred Wi-Fi failure. These historical predicates are never merged with cohort-level replay.

The denominator discrepancy calculation explicitly reconciles numerator and eligible population. Seasonal composition is evaluated on two common-support strata with pooled weights, comparing observed and standardized outcome-rate differences without causal attribution.

[Machine-readable coverage](../examples/evidence-calculation-v099/coverage-summary.json) reflects only exact synthetic calculated routes.

```sh
python scripts/build_fwa_calculation.py --release 99 --check
python scripts/build_fwa_calculation.py --release 99 --expand positive --output /tmp/aiku-fwa-99-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v099/definition.json --snapshot /tmp/aiku-fwa-99-dl-snapshot.json --overlay examples/evidence-calculation-v099/overlay.json --request examples/evidence-calculation-v099/request-dl.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_fwa_calculation.py --release 99 --expand positive-ul --output /tmp/aiku-fwa-99-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v099/definition.json --snapshot /tmp/aiku-fwa-99-ul-snapshot.json --overlay examples/evidence-calculation-v099/overlay.json --request examples/evidence-calculation-v099/request-ul.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v099/definition-qualification.json --snapshot examples/evidence-calculation-v099/positive-qualification.json --overlay examples/evidence-calculation-v099/overlay-qualification.json --request examples/evidence-calculation-v099/request-dl-qualification.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v099/definition-busy-hour.json --snapshot examples/evidence-calculation-v099/positive-busy-hour.json --overlay examples/evidence-calculation-v099/overlay-busy-hour.json --request examples/evidence-calculation-v099/request-dl-busy-hour.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-busy-hour-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v099/definition-wifi.json --snapshot examples/evidence-calculation-v099/positive-wifi.json --overlay examples/evidence-calculation-v099/overlay-wifi.json --request examples/evidence-calculation-v099/request-dl-wifi.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-home-wifi-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
```
