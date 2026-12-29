# v0.88 — NR multi-connectivity — carrier aggregation and SCell scheduling

Definition 0.61.0, 40 additional required routes. NR multi-connectivity: **120/216 (55.6%)**, 30/54 hypotheses; overall **2,311/3,671 (63.0%)**, 574/914 complete hypotheses and 1666 distinct calculator IDs.

New mechanisms:

- `nr.mc.ca-config-gap`
- `nr.mc.ca-config-failure`
- `nr.mc.ca-dormant-state`
- `nr.mc.scell-activation-gap`
- `nr.mc.scell-activation-latency`
- `nr.mc.scell-active-no-grants`
- `nr.mc.scell-deactivation-churn`
- `nr.mc.scell-granted-low-goodput`
- `nr.mc.cross-carrier-control`
- `nr.mc.ul-ca-eligibility`


The comparison registry declares source-owned typed inputs, independent outcome and corroboration predicates, unit-aware observed fractions, timing differences and same-unit comparisons as applicable. Input observations have exact eligible population, aligned sample IDs, context, direction and complete capture. Missing, conflicting, impossible or inapplicable evidence remains unknown; known alternative explanations refute the discriminator. A verified binary state or event is a normalized source observation, not a vendor counter or a derived conclusion from absent data.

Positive samples are separate engineered observation populations per mechanism, not simultaneous network faults. Synthetic illustrative thresholds are neither 3GPP limits nor operator policy. Real vendor counter/procedure/metadata normalization, configured eligibility and actual validation remain onboarding tasks. No live collection, subscriber identifiers, packet payload or network changes. Large comparison snapshots regenerate from exact digest-pinned manifests rather than being duplicated in Git.

The original SCG-active-no-data e2/e3 are implemented under historical definition 0.60.1, separately pinned to the original session/cell-group/direction routes. The known unique eligible/routed/granted/delivered bytes provide a routing, grant and delivery account; policy deferral, MCG-only placement, duplicate accounting and absent demand are excluded. Unknown mapping, unresolved bytes and incomplete capture remain unknown. The SCG historical predicates are not merged into the comparison replay.

UL CA eligibility (and UL shared-power once added) are direction-restricted; the positive replay uses UL scope. A DL request for UL-specific predicates remains unknown, not refuted.

[Machine-readable coverage](../examples/evidence-calculation-v088/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_mc_calculation.py --release 88 --check
python scripts/build_mc_calculation.py --release 88 --expand positive --output /tmp/aiku-mc-88-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v088/definition.json --snapshot /tmp/aiku-mc-88-snapshot.json --overlay examples/evidence-calculation-v088/overlay.json --request examples/evidence-calculation-v088/request-ul.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v088/definition-scg.json --snapshot examples/evidence-calculation-v088/positive-scg.json --overlay examples/evidence-calculation-v088/overlay-scg.json --request examples/evidence-calculation-v088/request-dl-scg.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-catalog.yaml --capabilities examples/capabilities/telecom.yaml
```
