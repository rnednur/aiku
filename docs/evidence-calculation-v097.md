# v0.97 — FWA transport, application, DNS, delay and measurement boundaries

Definition 0.70.0, 40 newly implemented required routes. FWA: **240/288 (83.3%)**, 60/72 hypotheses; overall **2,647/3,671 (72.1%)**, 658/914 complete hypotheses and 1919 distinct calculator IDs.

New mechanisms:

- `fwa.exp.transport-service-gap`
- `fwa.exp.external-endpoint-gap`
- `fwa.exp.dns-resolution-gap`
- `fwa.exp.tcp-service-limitation`
- `fwa.exp.delay-sensitive-experience`
- `fwa.exp.test-endpoint-mismatch`
- `fwa.exp.short-test-burst-bias`
- `fwa.exp.lan-wan-metric-mix`
- `fwa.exp.deadline-loss-mix`
- `fwa.exp.multi-boundary-impairment`


Comparison calculators use source-owned typed inputs, independently qualified observations and corroboration, known alternative explanations, exact cohort and sample identities, and explicit current/baseline comparisons. Mechanisms include observed state/event predicates, resource fractions, matched dBm differences (never summed logarithmic powers), rate or delay deltas, interval calibration, unique payload accounting, and cohort comparisons as applicable. The 5 dB RF-drop criterion and all other synthetic thresholds are illustrative, not operator policy. Unknown, impossible, conflicted or inapplicable evidence stays unknown; an observed confounder refutes the discriminator.

NR represents dual-compatible units in the synthetic fixtures; LTE-specific vendor mappings and validation are not claimed. Larger snapshots regenerate from digest-pinned manifests. Positive DL and UL scenarios preserve direction applicability; the UL-only starvation/power and DL-only starvation predicates stay unknown in the opposite direction, not refuted. Independent synthetic positives are not simultaneous network failures. No live measurements, subscriber identities, payloads, network changes, or vendor mapping.

The historical qualification-calibration predicates e2/e3 remain separately scoped (0.65.1) to exact premise/gateway/candidate cell/path/session/direction observations. A measured outcome outside the applicable forecast interval is assessed only after validating installation, geometry, actual serving association, applied assumptions, and observed scope. This is calibration evidence, not causal proof.

Busy-hour e2/e3 (0.67.1) use the original exact premise/gateway/cell/session/path scope, resource usage/usable capacity, grant and unique radio delivery, and active demand; policy, local device, RF, transport, or core explanations exclude the candidate.

Home Wi-Fi e2/e3 (0.68.1) use exact historical scope, independent eligible local and WAN test denominators and link observations. WAN deficit or other local/nonlocal limitations are treated as confounders, not inferred Wi-Fi failure. These historical predicates are never merged with cohort-level replay.

[Machine-readable coverage](../examples/evidence-calculation-v097/coverage-summary.json) reflects only exact synthetic calculated routes.

```sh
python scripts/build_fwa_calculation.py --release 97 --check
python scripts/build_fwa_calculation.py --release 97 --expand positive --output /tmp/aiku-fwa-97-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v097/definition.json --snapshot /tmp/aiku-fwa-97-dl-snapshot.json --overlay examples/evidence-calculation-v097/overlay.json --request examples/evidence-calculation-v097/request-dl.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_fwa_calculation.py --release 97 --expand positive-ul --output /tmp/aiku-fwa-97-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v097/definition.json --snapshot /tmp/aiku-fwa-97-ul-snapshot.json --overlay examples/evidence-calculation-v097/overlay.json --request examples/evidence-calculation-v097/request-ul.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v097/definition-qualification.json --snapshot examples/evidence-calculation-v097/positive-qualification.json --overlay examples/evidence-calculation-v097/overlay-qualification.json --request examples/evidence-calculation-v097/request-dl-qualification.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v097/definition-busy-hour.json --snapshot examples/evidence-calculation-v097/positive-busy-hour.json --overlay examples/evidence-calculation-v097/overlay-busy-hour.json --request examples/evidence-calculation-v097/request-dl-busy-hour.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-busy-hour-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v097/definition-wifi.json --snapshot examples/evidence-calculation-v097/positive-wifi.json --overlay examples/evidence-calculation-v097/overlay-wifi.json --request examples/evidence-calculation-v097/request-dl-wifi.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-home-wifi-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
```
