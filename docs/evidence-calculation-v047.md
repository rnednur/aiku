# v0.47 — completed NR RF calculation family

Definition 0.20.0 adds 32 required routes and 24 calculators for the remaining eight RF hypotheses. The original 216 targets, calculator identities and illustrative criteria are retained. **All 62 RF hypotheses and all 248 required routes now have synthetic calculations (187 RF calculator IDs).** Combined with NR DL throughput, UL throughput and capacity, AIKU reaches 783/3,671 required routes (21.3%), 192/914 complete hypotheses and 513 distinct calculator IDs.

Implementation coverage is not production accuracy, data availability, learned causal evidence or authority to make changes.

| Hypothesis | Auditable comparison |
|---|---|
| Measurement scope mismatch | Compare actual definition fingerprints (signal, unit, direction, aggregation); reconcile adverse classifications before/after under the same complete eligible population; independently quantify any residual RF/service deficit. No subtraction of unlike-unit values. |
| Sampling gap | Distinct eligible, actually assessed and representative sample counts against applicable local sampling requirement; compare actual independent survey availability; partition actual observed service, observed no service and explicitly unobserved opportunities. Zero observed opportunities do not establish bad coverage. |
| Cohort selection | Exact two exhaustive stable strata, separate counts and adverse fractions, minimum resolved sample count in each period, two-stratum total variation, reference-composition standardization and independent survey comparison. No average of dBm values or hidden sparse strata. |
| Location error | Compare qualified recorded and independently verified positions in a common local metric frame and location uncertainty relative to feature scale; conserve original/corrected spatial attribution including unresolved records; corroborate with independently verified coordinates. RF power is not location evidence. |
| Spatial deterioration | Matched longitudinal power/quality and independent adverse service opportunities; compare known source semantics, site availability, configuration and environment state. State changes are recorded, not declared causal. |
| Reference-power residual | Existing pinned model and measured reference power, signed measured-minus-predicted excess over combined validated uncertainty plus margin, independently reproduced survey residual, model inputs/measurement/timing controls. Opposing qualifying residual directions across bins refute coherence. |
| Quality residual | Existing pinned predicted and measured quality; compare wanted power, calibrated undesired energy and actual activity on matched resources, verify directly observed beam/signal identity and input/timing context. Missing actual beam evidence stays unknown. |
| Model miscalibration | Coherent signed power residual under validated measurement scope, concrete independently corroborated geometry input discrepancy (antenna height above common datum in this implementation), authorized existing offline held-out re-evaluation with independently verified disjoint populations and stable measured network context. Report held-out MAE and improvement or repeatable residual, not a recommendation to change antenna settings. |

## Synthetic assumptions

New criteria illustrate classification and composition changes of 0.2, within-stratum change tolerance 0.05, minimum three samples per stratum, 10 m location displacement floor and 0.5 feature scale fraction, 3 m independent coordinate agreement, 0.7 minimum resolved spatial fraction, 3 dB residual margin **beyond** validated uncertainty, 10 ms model time tolerance, 0.1 activity tolerance and 5 dB held-out MAE improvement criterion. These are invented test values, not standards, device limits, operational recommendations or proof of calibration. The two-stratum and antenna-height comparisons are deliberately bounded cases; richer stratification and other model inputs require explicit approved extension.

Repeated independently qualified observations are required in matched bins. Missing, incomplete, contradictory, stale or inapplicable records remain unknown. A qualified non-adverse result is refuted, not unknown. No model execution, collection or network control is supplied.

## Replay and production boundary

Seventeen deterministic scenarios: eight new isolated hypotheses, two earlier CSI/SRS cases, normal DL/UL, incomplete sources, missing CSI, missing direct beam evidence, sparse cohort and opposite residual directions. Three representative full JSON snapshots are committed; all scenarios have exact digests and expected states. Recreate any other standard JSON snapshot with the builder.

```sh
python scripts/build_rf_calculation_v047.py --check
python scripts/build_rf_calculation_v047.py --expand sampling-gap --output /tmp/aiku-sampling.json
aiku calculate-evidence --definition examples/evidence-calculation-v047/definition.json --snapshot /tmp/aiku-sampling.json --overlay examples/evidence-calculation-v047/overlay.json --request examples/evidence-calculation-v047/request-dl.json --pack knowledge/packs/nr-rf-coverage --bindings examples/evidence-bindings/nr-rf-coverage-v023-catalog.yaml --capabilities examples/capabilities/telecom-v0.9.yaml
```

Production requires approved measurement definitions and aggregation, explicit observation and censoring ledgers, coordinate uncertainty/lineage, cohorts, actual service and configuration context, versioned calibrated prediction artifact lineage, actual beam/resource context, uncertainty and held-out validation. Existing route bindings are preserved. No operator or vendor data was used.

Next: extend the same read-only calculation discipline to the remaining NR diagnostic families, starting with the next catalog pack after RF.
