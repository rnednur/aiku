# v0.92 — FWA qualification, location, material, geometry and capacity forecasts

Definition 0.65.0, 40 newly implemented required routes. FWA: **40/288 (13.9%)**, 10/72 hypotheses; overall **2,447/3,671 (66.7%)**, 608/914 complete hypotheses and 1769 distinct calculator IDs.

New mechanisms:

- `fwa.exp.address-location-uncertain`
- `fwa.exp.building-geometry-gap`
- `fwa.exp.install-scenario-mismatch`
- `fwa.exp.material-assumption-gap`
- `fwa.exp.qualification-calibration-gap`
- `fwa.exp.qualification-capacity-gap`
- `fwa.exp.concurrency-forecast-gap`
- `fwa.exp.candidate-serving-mismatch`
- `fwa.exp.terrain-obstruction`
- `fwa.exp.building-entry-loss`


Comparison calculators use source-owned typed inputs, independently qualified observations and corroboration, known alternative explanations, exact cohort and sample identities, and explicit current/baseline comparisons. Mechanisms include observed state/event predicates, resource fractions, matched dBm differences (never summed logarithmic powers), rate or delay deltas, interval calibration, unique payload accounting, and cohort comparisons as applicable. The 5 dB RF-drop criterion and all other synthetic thresholds are illustrative, not operator policy. Unknown, impossible, conflicted or inapplicable evidence stays unknown; an observed confounder refutes the discriminator.

NR represents dual-compatible units in the synthetic fixtures; LTE-specific vendor mappings and validation are not claimed. Larger snapshots regenerate from digest-pinned manifests. Positive DL and UL scenarios preserve direction applicability; the UL-only starvation/power and DL-only starvation predicates stay unknown in the opposite direction, not refuted. Independent synthetic positives are not simultaneous network failures. No live measurements, subscriber identities, payloads, network changes, or vendor mapping.

The historical qualification-calibration predicates e2/e3 remain separately scoped (0.65.1) to exact premise/gateway/candidate cell/path/session/direction observations. A measured outcome outside the applicable forecast interval is assessed only after validating installation, geometry, actual serving association, applied assumptions, and observed scope. This is calibration evidence, not causal proof.

[Machine-readable coverage](../examples/evidence-calculation-v092/coverage-summary.json) reflects only exact synthetic calculated routes.

```sh
python scripts/build_fwa_calculation.py --release 92 --check
python scripts/build_fwa_calculation.py --release 92 --expand positive --output /tmp/aiku-fwa-92-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v092/definition.json --snapshot /tmp/aiku-fwa-92-dl-snapshot.json --overlay examples/evidence-calculation-v092/overlay.json --request examples/evidence-calculation-v092/request-dl.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_fwa_calculation.py --release 92 --expand positive-ul --output /tmp/aiku-fwa-92-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v092/definition.json --snapshot /tmp/aiku-fwa-92-ul-snapshot.json --overlay examples/evidence-calculation-v092/overlay.json --request examples/evidence-calculation-v092/request-ul.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-experience-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v092/definition-qualification.json --snapshot examples/evidence-calculation-v092/positive-qualification.json --overlay examples/evidence-calculation-v092/overlay-qualification.json --request examples/evidence-calculation-v092/request-dl-qualification.json --pack knowledge/packs/fwa-experience --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
```
