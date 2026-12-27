# v0.45 — NR RF interference intelligence

Definition 0.18.0 extends the RF family without changing the 116 earlier target pins, calculators or criteria. All inputs are synthetic, typed, independently prequalified matched observations. No vendor field, proprietary data, spectrum acquisition, RF simulation, source attribution or network control is supplied.

| Group | New hypotheses | Required routes |
|---|---|---:|
| Co-channel / competing references | Co-channel interference, reference pollution | 8 |
| Receiver frequency and power | Adjacent-channel, UL interference, receiver blocking | 12 |
| Time and synchronization | Cross-link, synchronization mismatch, intermittent interference | 12 |
| Unexplained energy / mixing | External interference, intermodulation | 8 |
| Receiver health | Noise-floor shift, receiver-branch impairment | 8 |
| Total | 12 | 48 |

RF implementation now covers 164/248 routes (66.1%) across 41/62 hypotheses, with 124 RF calculator identities. Across completed NR DL/UL throughput and capacity plus RF: 699/3,671 routes (19.0%), 171/914 complete hypotheses, 450 distinct calculator identities. Counts indicate logical implementation, not validated diagnostic accuracy.

## Evidence methods

- Calibrated before/after undesired-energy and quality differences are in dB; comparable measured desired power and matched signal/resource identity are explicit. The engine summarizes **paired dB differences**, not aggregate linear RF power from averaging dBm. Same-source repeated accounts and independent sources reconcile exact identities and population lineage.
- Resource intersections conserve independently resolved victim, contributor, intersection and common-grid counts (including the inclusion-exclusion lower bound). Actual overlap fractions use actual victim opportunities, not configured load. Independent actual timing and topology are required. Reference pollution uses three distinct eligible reference identities, measured power spread, matched clearer/crowded context and an actual overlap or observed ambiguity, rather than strong neighbors alone.
- Adjacent and off-channel evidence compares actual disjoint observed frequency intervals, matched in-band controls, actual receiver context and independent measured receiver response. Overlap alone cannot establish adjacent coupling or blocking.
- UL interference, cross-link and synchronization calculations require affected UL scope. Active UE power, PHR, matched desired receive quality, actual UL allocation, actual DL/UL direction observations, clock uncertainty, and known intended direction pattern help discriminate alternative explanations. Timing discrepancies use the conservative excess over known uncertainty.
- External interference describes **unexplained observed energy within a declared candidate assessment**, not a confirmed external emitter. Known plausible activity must be resolved; a distinct independently observed point or interval corroborates frequency/energy. Intermodulation checks two-source second/third-order integer product compatibility and actual event/non-event correlation plus an independent existing inspection/passive artifact. Unsupported mixing orders remain unknown. No arithmetic result alone establishes PIM or identifies an emitter.
- Noise floor compares calibrated quiet-resource observations; gain/report semantics and known activity are controlled. Receive branch calculations compare actual calibrated branch power residual against expected weighting and matched control branch, with correlated link quality and independent beam/receiver context.
- Intermittent interference uses ordered actual time samples, bounded successive episodes with observed before/after, matched non-event controls and independent time/energy evidence. Missing or skipped observations are unknown, not zero energy.

New synthetic-only illustrative criteria: 4 dB three-source power spread; 5,000 kHz adjacent separation, 10,000 kHz off-channel minimum gap, 2 us maximum alignment uncertainty, 5 us timing discrepancy beyond uncertainty, 10 kHz spectral residual, 25 s maximum sample spacing and at least two bounded episodes. Earlier illustrative thresholds remain pinned. These are **not** specifications, operational thresholds, device limits, or recommendations.

## Replay

```sh
python scripts/build_rf_calculation_v045.py --check
aiku calculate-evidence --definition examples/evidence-calculation-v045/definition.json --snapshot examples/evidence-calculation-v045/crosslink-interference.json --overlay examples/evidence-calculation-v045/overlay.json --request examples/evidence-calculation-v045/request-ul.json --pack knowledge/packs/nr-rf-coverage --bindings examples/evidence-bindings/nr-rf-coverage-v023-catalog.yaml --capabilities examples/capabilities/telecom-v0.9.yaml
```

Nineteen scenarios: 12 new isolated impairments, four earlier RF cases, normal DL and UL, incomplete source coverage. Baseline only supplies common anomaly fields; other comparisons are prequalified paired observations/artifacts in the current bin. Production integration requires actual spectrum/receiver telemetry, time-frequency resource traces, UE power context, calibration, topology and independent approved metadata mappings. Missing, inconsistent, stale, nonapplicable or incomplete evidence remains unknown. A supported hypothesis is review-only.

Next: PCI identity ambiguity, beam/beam-recovery mechanisms, measurement quality and propagation/model residuals.
