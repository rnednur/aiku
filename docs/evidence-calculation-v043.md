# v0.43 — foundational NR RF coverage calculations

The fourth calculation family starts the existing NR RF coverage pack, without changing knowledge units, predicates, source contracts, capability bindings, or the completed DL, UL and capacity calculation registries. The definition version is 0.16.0 with independent schema and calculator namespace. All observations, thresholds and artifact identities are deliberately synthetic.

| Group | Hypotheses | New required routes |
|---|---|---:|
| Basic availability | Dead zone, weak outdoor, coverage gap | 12 |
| Buildings | Weak indoor, deep indoor, basement, vertical coverage, indoor-system gap | 20 |
| Propagation | Terrain shadow, clutter shadow | 8 |
| Layer and direction | Low-band-only, high-band eligibility, uplink coverage | 12 |
| Resilience and continuity | Redundancy gap, corridor gap | 8 |
| Total | 15 of 62 RF units | 60 of 248 |

The family shares a qualified RF/measurement/service discrepancy gate and implements 45 independent hypothesis predicates. It preserves the three completed packs: 140 DL + 203 UL + 192 capacity + 60 RF = 595 of 3,671 corpus required routes (16.2%); 145 of 914 complete units (15.9%); 372 distinct calculator identities. RF coverage alone is 24.2%. These counts are logical implementation coverage, not field validation.

## Evidence and arithmetic

- Independently qualified matched ordered observation cohorts, exact source context, unique bin lineage, explicit completeness and population identity, typed units, exact rational arithmetic and sustained bins.
- Paired same-signal-type received-power decrements in dB, independent survey agreement, actual interior depth/elevation separation, and matched viable service. No averaging of dBm to estimate linear received power; only paired dB differences are summarized.
- Candidate eligibility, assessed and viable counts reconcile independently; a missing report is never interpreted as no viable source. Indoor expected, operational and contributing counts conserve. RF-stage failure distinguishes resolved non-RF stages.
- Terrain/LOS and backup-service results use existing, pinned synthetic approved model artifacts and independent measured evidence. The implementation does not calculate propagation, generate terrain, run a simulation or predict outage.
- Corridor intervals use bounded contiguous measured poor points, qualified adjacent service, strict monotonic distances and maximum sampling gaps. No inference across missing locations.
- Higher-band eligibility uses actual missing reports and qualified eligible comparisons, not missing samples or absolute power comparison across signal types. UL coverage requires affected UL scope with explicitly paired viable DL evidence, actual UL demand, receive/service outcomes, reconciled transmit-limit margin and interference-rise comparison.

Illustrative criteria: three 300-second bins, at least six matched observations per bin, 0.66 sustained-bin fraction, 0.6 joint adverse fraction, 8 dB decrement, 2 dB survey tolerance, 3 m geometry separation, 30 m maximum route gap, 50 m minimum bounded poor interval, 2 dB UL transmit margin, 3 dB interference rise. They are **not** RF design/optimization thresholds or vendor KPIs. Normalization must be independently qualified by the data owner; binary input outcomes are observed and resolved upstream, never assumed from absence. The 19 contracted sources are synthetic normalization boundaries, not connector implementations.

## Replay

```sh
python scripts/build_rf_calculation_v043.py --check
aiku calculate-evidence --definition examples/evidence-calculation-v043/definition.json --snapshot examples/evidence-calculation-v043/uplink-coverage.json --overlay examples/evidence-calculation-v043/overlay.json --request examples/evidence-calculation-v043/request-ul.json --pack knowledge/packs/nr-rf-coverage --bindings examples/evidence-bindings/nr-rf-coverage-v023-catalog.yaml --capabilities examples/capabilities/telecom-v0.9.yaml
```

Fifteen isolated impairment scenarios, normal DL and UL, and incomplete evidence exercise all 60 exact target routes. Unknown is retained for incomplete, inconsistent, unsupported or nonapplicable inputs; a fully supported hypothesis is a review candidate, not proof or permission. No actual network data, vendor-specific measurement definitions, drive-test integrations, GIS, RF model, or interventions are included.

Next: expand the 47 remaining RF units, especially footprint and antenna geometry, interference and beam-level mechanisms. Bind real data only through versioned metadata and approved normalization evidence.
