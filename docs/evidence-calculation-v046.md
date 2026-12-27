# v0.46 — PCI identity, beam and recovery evidence

Definition 0.19.0 extends the vendor-neutral synthetic RF family with 52 routes across 13 hypotheses, retaining all 164 earlier target pins, criteria and calculators.

| Group | New hypotheses | Required routes |
|---|---|---:|
| PCI identity | Collision, confusion, alias | 12 |
| Beam coverage and selection | SSB/data mismatch, beam coverage hole, suboptimal selection, switching instability, sudden blockage | 20 |
| Failure and recovery | Beam failure, no viable recovery candidate, unsuccessful recovery attempt | 12 |
| Evidence quality | CSI aging, SRS/data beam discrepancy | 8 |
| Total | 13 | 52 |

Coverage: **216/248 RF required routes (87.1%), 54/62 complete RF hypotheses, 163 RF calculator IDs**. Across the completed DL/UL throughput and capacity packs plus RF: **751/3,671 required routes (20.5%), 184/914 complete hypotheses, 489 distinct calculator IDs**. These count implementation, not diagnostic accuracy or production data availability.

## Evidence methods and boundaries

- PCI collision requires distinct full cell identities and matched actual PCI/frequency; an overlapping footprint and observed access/measurement/service impact are separate evidence. PCI confusion requires distinct source and applicable target identities with documented observed target resolution. Alias uses actual lookup multiplicity and conserved original/reconciled identity record partitions; unresolved records are excluded rather than attributed to a cell.
- SSB/data beam mismatch requires independently measured actual scheduled data-resource quality, data throughput, actual association and matched demand, allocation and interference controls. SSB alone is not CSI. The direct data-beam and CSI age recipes apply to DL scope.
- A coverage hole requires bounded, spatially coherent zero-viable observations with complete eligible candidate assessment, good bounding locations and independent assessed alternate accounting. Coverage geometry and measurement opportunity must agree.
- Beam selection compares distinct actual eligible serving and candidate measurements with actual persistence and independently observed alternate delivery. It does not predict a hypothetical alternate throughput. Switching normalizes distinct transitions by actual observation duration and intersects qualified event and service-gap intervals, while controlling motion/channel variation.
- Sudden blockage compares ordered actual abrupt desired-path decrease and recovery, independent observed relevant obstruction/path evidence and stable undesired energy. Neither a model prediction nor a missing report proves blockage.
- Beam failure uses positive monitored opportunity and actual detection/trigger counts. Recovery candidate absence requires complete configured/eligible/assessed/viable accounting, actual recovery event and applicability. Attempt failure requires complete outcome partition, no pending or unresolved events, actual usable candidate, applicable resource opportunity, and capture through the documented completion deadline. Unobserved recovery is not a failed attempt.
- CSI age is actual measurement-to-use time, with ordered measurement/report/use timestamps, direct lineage, independent quality error and matched variability, motion, interference and clock context. Missing CSI must remain unknown. SRS (UL only) reconciles actual expected/observed/verified-missing/degraded sounding opportunities and separately qualified measured SRS/PUSCH margins with UE power/PHR and resource controls.

New illustrative synthetic criteria: 0.2 minimum reassignment fraction; 5 dB candidate quality advantage; 40 ms persistence; 0.5 m/s maximum motion delta; 0.5 events/s switch rate increase; 20 ms evidence-age increase. Values are **not** standards, vendor thresholds or operational recommendations. All real input definitions, applicability, capture completeness and thresholds require approved source mappings.

## Replay

To avoid duplicating the growing pinned snapshots, five representative full snapshots are checked in. All 20 distinct scenarios (13 new, three earlier, normal DL/UL, incomplete and missing CSI) have exact committed snapshot digests and expected per-route states. The deterministic builder can expand any scenario to an ordinary JSON snapshot; no runtime format change is required.

```sh
python scripts/build_rf_calculation_v046.py --check
python scripts/build_rf_calculation_v046.py --expand recovery-attempt-failure --output /tmp/aiku-recovery.json
aiku calculate-evidence --definition examples/evidence-calculation-v046/definition.json --snapshot /tmp/aiku-recovery.json --overlay examples/evidence-calculation-v046/overlay.json --request examples/evidence-calculation-v046/request-dl.json --pack knowledge/packs/nr-rf-coverage --bindings examples/evidence-bindings/nr-rf-coverage-v023-catalog.yaml --capabilities examples/capabilities/telecom-v0.9.yaml
```

Missing, nonapplicable, unqualified, incomplete or inconsistent evidence remains unknown. No data collection, control or network execution is authorized. Production needs actual identity inventory, beam/measurement and trace capture definitions, event/outcome accounting, timestamps and vendor/operator criteria from approved sources.

Next: the remaining eight RF measurement-quality and propagation/model-residual hypotheses.
