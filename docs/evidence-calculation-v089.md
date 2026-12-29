# v0.89 — NR multi-connectivity — split bearer, PDCP and inter-node boundaries

Definition 0.62.0, 40 additional required routes. NR multi-connectivity: **160/216 (74.1%)**, 40/54 hypotheses; overall **2,351/3,671 (64.0%)**, 584/914 complete hypotheses and 1696 distinct calculator IDs.

New mechanisms:

- `nr.mc.bearer-placement-mismatch`
- `nr.mc.split-bearer-routing`
- `nr.mc.split-bearer-recovery`
- `nr.mc.pdcp-reorder-leg`
- `nr.mc.duplication-accounting`
- `nr.mc.leg-traffic-attribution`
- `nr.mc.inter-node-association`
- `nr.mc.inter-node-userplane-gap`
- `nr.mc.bearer-path-delay`
- `nr.mc.anchor-control-bottleneck`


The comparison registry declares source-owned typed inputs, independent outcome and corroboration predicates, unit-aware observed fractions, timing differences and same-unit comparisons as applicable. Input observations have exact eligible population, aligned sample IDs, context, direction and complete capture. Missing, conflicting, impossible or inapplicable evidence remains unknown; known alternative explanations refute the discriminator. A verified binary state or event is a normalized source observation, not a vendor counter or a derived conclusion from absent data.

Positive samples are separate engineered observation populations per mechanism, not simultaneous network faults. Synthetic illustrative thresholds are neither 3GPP limits nor operator policy. Real vendor counter/procedure/metadata normalization, configured eligibility and actual validation remain onboarding tasks. No live collection, subscriber identifiers, packet payload or network changes. Large comparison snapshots regenerate from exact digest-pinned manifests rather than being duplicated in Git.

The original SCG-active-no-data e2/e3 are implemented under historical definition 0.60.1, separately pinned to the original session/cell-group/direction routes. The known unique eligible/routed/granted/delivered bytes provide a routing, grant and delivery account; policy deferral, MCG-only placement, duplicate accounting and absent demand are excluded. Unknown mapping, unresolved bytes and incomplete capture remain unknown. The SCG historical predicates are not merged into the comparison replay.

UL CA eligibility (and UL shared-power once added) are direction-restricted; the positive replay uses UL scope. A DL request for UL-specific predicates remains unknown, not refuted.

[Machine-readable coverage](../examples/evidence-calculation-v089/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_mc_calculation.py --release 89 --check
python scripts/build_mc_calculation.py --release 89 --expand positive --output /tmp/aiku-mc-89-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v089/definition.json --snapshot /tmp/aiku-mc-89-snapshot.json --overlay examples/evidence-calculation-v089/overlay.json --request examples/evidence-calculation-v089/request-ul.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v089/definition-scg.json --snapshot examples/evidence-calculation-v089/positive-scg.json --overlay examples/evidence-calculation-v089/overlay-scg.json --request examples/evidence-calculation-v089/request-dl-scg.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-catalog.yaml --capabilities examples/capabilities/telecom.yaml
```
