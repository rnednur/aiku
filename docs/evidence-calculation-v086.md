# v0.86 — NR multi-connectivity — eligibility and secondary-node addition

Definition 0.59.0, 40 additional required routes. NR multi-connectivity: **40/216 (18.5%)**, 10/54 hypotheses; overall **2,231/3,671 (60.8%)**, 554/914 complete hypotheses and 1606 distinct calculator IDs.

New mechanisms:

- `nr.mc.endc-eligibility`
- `nr.mc.capability-combination`
- `nr.mc.feature-set-limit`
- `nr.mc.addition-not-attempted`
- `nr.mc.measurement-addition-gap`
- `nr.mc.sn-prep-reject`
- `nr.mc.sn-prep-timeout`
- `nr.mc.sn-ue-config-gap`
- `nr.mc.pscell-access-gap`
- `nr.mc.sn-addition-latency`


The comparison registry declares source-owned typed inputs, independent outcome and corroboration predicates, unit-aware observed fractions, timing differences and same-unit comparisons as applicable. Input observations have exact eligible population, aligned sample IDs, context, direction and complete capture. Missing, conflicting, impossible or inapplicable evidence remains unknown; known alternative explanations refute the discriminator. A verified binary state or event is a normalized source observation, not a vendor counter or a derived conclusion from absent data.

Positive samples are separate engineered observation populations per mechanism, not simultaneous network faults. Synthetic illustrative thresholds are neither 3GPP limits nor operator policy. Real vendor counter/procedure/metadata normalization, configured eligibility and actual validation remain onboarding tasks. No live collection, subscriber identifiers, packet payload or network changes. Large comparison snapshots regenerate from exact digest-pinned manifests rather than being duplicated in Git.

[Machine-readable coverage](../examples/evidence-calculation-v086/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_mc_calculation.py --release 86 --check
python scripts/build_mc_calculation.py --release 86 --expand positive --output /tmp/aiku-mc-86-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v086/definition.json --snapshot /tmp/aiku-mc-86-snapshot.json --overlay examples/evidence-calculation-v086/overlay.json --request examples/evidence-calculation-v086/request-ul.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
