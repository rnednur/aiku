# v0.91 — NR multi-connectivity — SA selection, registration, sessions and SA/NSA cohorts (MC inventory complete)

Definition 0.64.0, 16 additional required routes. NR multi-connectivity: **216/216 (100.0%)**, 54/54 hypotheses; overall **2,407/3,671 (65.6%)**, 598/914 complete hypotheses and 1738 distinct calculator IDs.

New mechanisms:

- `nr.mc.sa-selection-gap`
- `nr.mc.sa-registration-gap`
- `nr.mc.sa-session-gap`
- `nr.mc.sa-nsa-cohort-mix`


The comparison registry declares source-owned typed inputs, independent outcome and corroboration predicates, unit-aware observed fractions, timing differences and same-unit comparisons as applicable. Input observations have exact eligible population, aligned sample IDs, context, direction and complete capture. Missing, conflicting, impossible or inapplicable evidence remains unknown; known alternative explanations refute the discriminator. A verified binary state or event is a normalized source observation, not a vendor counter or a derived conclusion from absent data.

Positive samples are separate engineered observation populations per mechanism, not simultaneous network faults. Synthetic illustrative thresholds are neither 3GPP limits nor operator policy. Real vendor counter/procedure/metadata normalization, configured eligibility and actual validation remain onboarding tasks. No live collection, subscriber identifiers, packet payload or network changes. Large comparison snapshots regenerate from exact digest-pinned manifests rather than being duplicated in Git.

The original SCG-active-no-data e2/e3 are implemented under historical definition 0.60.1, separately pinned to the original session/cell-group/direction routes. The known unique eligible/routed/granted/delivered bytes provide a routing, grant and delivery account; policy deferral, MCG-only placement, duplicate accounting and absent demand are excluded. Unknown mapping, unresolved bytes and incomplete capture remain unknown. The SCG historical predicates are not merged into the comparison replay.

UL CA eligibility (and UL shared-power once added) are direction-restricted; the positive replay uses UL scope. A DL request for UL-specific predicates remains unknown, not refuted.

Carrier utilization reconciles separate reported and reconstructed resource-time numerators and denominators.

The SA/NSA cohort-mix calculator compares observed mode outcome rates with a common-support, pooled-weight two-stratum standardization. It detects a contrast explained by population mix, not a causal effect of mode.

[Machine-readable coverage](../examples/evidence-calculation-v091/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_mc_calculation.py --release 91 --check
python scripts/build_mc_calculation.py --release 91 --expand positive --output /tmp/aiku-mc-91-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v091/definition.json --snapshot /tmp/aiku-mc-91-snapshot.json --overlay examples/evidence-calculation-v091/overlay.json --request examples/evidence-calculation-v091/request-ul.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v091/definition-scg.json --snapshot examples/evidence-calculation-v091/positive-scg.json --overlay examples/evidence-calculation-v091/overlay-scg.json --request examples/evidence-calculation-v091/request-dl-scg.json --pack knowledge/packs/nr-multiconnectivity --bindings examples/evidence-bindings/nr-multiconnectivity-catalog.yaml --capabilities examples/capabilities/telecom.yaml
```
