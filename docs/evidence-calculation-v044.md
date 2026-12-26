# v0.44 — NR RF footprint, antenna geometry, identity and overlap

Definition version 0.17.0 extends the RF calculation family while preserving the 60 v0.43 route pins, previous criteria and calculators unchanged. No knowledge-unit, source-contract, capability or evidence-predicate revisions are made.

| Group | New hypotheses | New required routes |
|---|---|---:|
| Intended extent | Overshoot, undershoot | 8 |
| Geometry and identity | Azimuth mismatch, downtilt mismatch, height mismatch, sector identity mismatch | 16 |
| Transmit and state | Transmit-path loss, branch imbalance, reference-power shift, unavailable layer | 16 |
| Dominance and overlap | Dominance tie, excess overlap, insufficient overlap, better neighbor | 16 |
| Total | 14 new hypotheses | 56 |

Cumulative RF implementation: 116/248 required routes (46.8%), 29/62 complete hypotheses, 88 distinct RF calculator IDs. Across the four packs: 140 DL + 203 UL + 192 capacity + 116 RF = **651/3,671 routes (17.7%)**, 159/914 complete hypotheses and 414 calculator IDs.

## Evidence calculations and safety

- Overshoot/undershoot compare actual resolved viable directional extent to applicable approved extent, then independently assess alternate paths and deployment/propagation context. No radius is inferred from an unobserved location.
- Circular signed azimuth differences correctly cross zero degrees; tilt uses a signed elevation-angle convention and verified uncertainty. Measured pattern displacement is separate from geometry metadata. Height compares a documented common datum; independently approved existing calibrated held-out model residuals with original and corrected geometry are measured, not simulated here.
- Sector identity reconciliation uses distinct full cell/carrier/panel associations and independently measured two-source spatial signatures; PCI cannot be used as a stand-alone join.
- Transmit-path loss compares independently calibrated insertion losses and matched signal decrements; branch imbalance compares actual signed branch difference against approved weighting and associated branch-linked quality. DL reference-power change uses a verified effective change, same-signal power response and unaffected control; independent data/control/service checks distinguish a measurement shift from actual service loss.
- Layer unavailability requires actual resolved interval bounds, prior useful path and tracked moved/lost service outcome. Candidate ledgers include eligible, assessed and viable counts; no missing-data-to-outage inference. Impact interval overlap uses exact arithmetic.
- Dominance and serving-choice calculations compare actual measured signals of distinct eligible identities under comparable reference semantics. Excess overlap requires a local approved design context, actual quality and relevant resource overlap. Insufficient overlap measures the longest observed contiguous two-viable interval using ordered locations and bounded sample spacing, not interpolating across missing observations.
- Inputs are synthetic, normalized, independently qualified observations with exact ordered sample population, scope, unique bin lineage, resolution and provenance. Missing/contradictory or nonapplicable input is unknown. DL-specific sector transmit-path/reference-power calculations are unknown in an UL scope. A supported predicate is evidence for review, never proof of a cause or authority to make changes.

New **illustrative**, non-operational criteria: 200 m footprint extent difference, 3 dB dominance margin, 4 degree geometry difference beyond known uncertainty, 5 degree displacement tolerance, 5 dB held-out residual improvement/path loss/quality change, 3 dB configured power shift, 6 dB better-alternate margin, 10% service-rate stability, 60% confirmed outage/resource overlap. No universal RF planning threshold is implied.

## Replay

```sh
python scripts/build_rf_calculation_v044.py --check
aiku calculate-evidence --definition examples/evidence-calculation-v044/definition.json --snapshot examples/evidence-calculation-v044/azimuth-mismatch.json --overlay examples/evidence-calculation-v044/overlay.json --request examples/evidence-calculation-v044/request-dl.json --pack knowledge/packs/nr-rf-coverage --bindings examples/evidence-bindings/nr-rf-coverage-v023-catalog.yaml --capabilities examples/capabilities/telecom-v0.9.yaml
```

Twenty scenarios exercise all 116 targets: 14 isolated new cases, three prior-family cases, normal DL/UL and incomplete context. Baseline records contain only the fields consumed by the common anomaly comparison; all other new approved comparisons are independently normalized current-window paired observations/artifacts. Neither snapshots nor model artifact tokens contain native vendor data, GIS layers, network commands, or real model runs. Integration requires approved geometry/datum, topology, OSS and calibrated measurement sources with versioned mappings.

Next: co-channel, adjacent-channel, UL, cross-link and external interference; then PCI ambiguity, beam/recovery, and model/measurement quality.
