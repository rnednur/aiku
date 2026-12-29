# v0.90 — NR multi-connectivity — RF, UL power, efficiency and mode integrity

Definition 0.63.0, 40 additional required routes. NR multi-connectivity: **200/216 (92.6%)**, 50/54 hypotheses; overall **2,391/3,671 (65.1%)**, 594/914 complete hypotheses and 1726 distinct calculator IDs.

New mechanisms:

- `nr.mc.secondary-interference`
- `nr.mc.weak-secondary-rf`
- `nr.mc.secondary-scheduler-gap`
- `nr.mc.ul-shared-power`
- `nr.mc.ca-rank-bandwidth`
- `nr.mc.ca-experience-delta`
- `nr.mc.ca-utilization-mix`
- `nr.mc.cohort-device-outlier`
- `nr.mc.mode-misclassification`
- `nr.mc.mode-transition-interruption`


The comparison registry declares source-owned typed inputs, independent outcome and corroboration predicates, unit-aware observed fractions, timing differences and same-unit comparisons as applicable. Input observations have exact eligible population, aligned sample IDs, context, direction and complete capture. Missing, conflicting, impossible or inapplicable evidence remains unknown; known alternative explanations refute the discriminator. A verified binary state or event is a normalized source observation, not a vendor counter or a derived conclusion from absent data.

Positive samples are separate engineered observation populations per mechanism, not simultaneous network faults. Synthetic illustrative thresholds are neither 3GPP limits nor operator policy. Real vendor counter/procedure/metadata normalization, configured eligibility and actual validation remain onboarding tasks. No live collection, subscriber identifiers, packet payload or network changes. Large comparison snapshots regenerate from exact digest-pinned manifests rather than being duplicated in Git.

The original SCG-active-no-data e2/e3 are implemented under historical definition 0.60.1, separately pinned to the original session/cell-group/direction routes. The known unique eligible/routed/granted/delivered bytes provide a routing, grant and delivery account; policy deferral, MCG-only placement, duplicate accounting and absent demand are excluded. Unknown mapping, unresolved bytes and incomplete capture remain unknown. The SCG historical predicates are not merged into the comparison replay.

UL CA eligibility (and UL shared-power once added) are direction-restricted; the positive replay uses UL scope. A DL request for UL-specific predicates remains unknown, not refuted.

Carrier utilization reconciles separate reported and reconstructed resource-time numerators and denominators.

[Machine-readable coverage](../examples/evidence-calculation-v090/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_mc_calculation.py --release 90 --check
python scripts/build_mc_calculation.py --release 90 --expand positive --output /tmp/aiku-mc-90-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v090/definition.json --snapshot /tmp/aiku-mc-90-snapshot.json --overlay examples/evidence-calculation-v090/overlay.json --request examples/evidence-calculation-v090/request-ul.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v090/definition-scg.json --snapshot examples/evidence-calculation-v090/positive-scg.json --overlay examples/evidence-calculation-v090/overlay-scg.json --request examples/evidence-calculation-v090/request-dl-scg.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-catalog.yaml --capabilities examples/capabilities/telecom.yaml
```
