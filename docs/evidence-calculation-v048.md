# v0.48 — NR mobility: measurements, reports and decision timing

Introduces synthetic calculation definition 0.21.0 for the existing NR mobility binding catalog. Ten hypotheses (40/240 required routes, 31 calculator IDs) now have reproducible calculations. Existing RF and throughput/capacity definitions are unchanged.

- A3: actual filtered relative quantity with source/target offsets, hysteresis and event margin, eligible viable neighbor, observed reporting opportunity, bounded complete report capture.
- A5: actual filtered serving and target thresholds with hysteresis, explicit candidate eligibility and measurement object/opportunity.
- TTT: entry/reset, actual impairment time, configured persistence and overlap interval, earlier viable opportunity and stage separation.
- Filtering: one-step replay of a documented first-order filter with actual coefficient and sampling; raw vs filtered change and clock/quantity/geometry controls. Not a vendor filter implementation.
- Hysteresis: actual reconciled ordered enter/leave counts and margin extrema; repeated crossings, near-boundary context and reverse travel controls.
- Measurement gap/object: eligible candidate and actual applicable opportunity counts and configured resources, explicit missing or wrong object identity, capability and policy checks. An unobserved report is not proof of an absent object.
- Quantity mismatch: actual configuration fingerprints, candidate ranking before and after comparable reconstruction.
- Report delivery: actual event generation, sent/received status with deadline and capture end, independent control/RLC delivery outcomes.
- Decision delay: actual delivered report, preparation/response/command stage durations, target eligibility, admission and policy.

The shared mobility gate compares actual eligible/adverse counts independently for mobility and service across matched approved baseline bins. Each diagnostic route requires the exact bound source set, complete qualified sample identity and lineage, conservation/ordering checks and a sustained qualified share. All settings and observations are invented; thresholds are illustrative test criteria, not operational recommendations or a standards implementation. No collection or control is authorized.

```sh
python scripts/build_mobility_calculation.py --release 48 --check
python scripts/build_mobility_calculation.py --release 48 --expand report-delivery --output /tmp/aiku-report.json
aiku calculate-evidence --definition examples/evidence-calculation-v048/definition.json --snapshot /tmp/aiku-report.json --overlay examples/evidence-calculation-v048/overlay.json --request examples/evidence-calculation-v048/request-dl.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```

Fourteen synthetic scenarios and exact snapshot digests include each impairment, normal DL/UL, incomplete sources and omitted measurement observation completeness. One representative snapshot is committed; others can be generated without changing the runtime snapshot format. Overall 823/3,671 routes (22.4%), 202/914 complete hypotheses and 544 distinct calculator IDs.
