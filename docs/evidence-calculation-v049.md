# v0.49 — NR mobility: directed neighbor, signaling and preparation

Definition 0.22.0 extends v0.48 by ten hypotheses and 40 required routes. Exact prior target and calculator pins remain unchanged.

| Hypothesis | Evidence calculation |
|---|---|
| Missing directed neighbor | Repeated viable candidate reports, no selection, independently verified directed relation availability and permitted target. |
| Excluded neighbor | Existing directed relation with actual configured exclusion, independent intended policy, capability and availability. |
| Identity ambiguity | Independently resolved full identity vs reported/selected target; complete assessed co-frequency candidates and observed footprint; actual misassociation, not PCI equality. |
| Xn unavailable | Conserved expected/attempted/prepared/failed/not-attempted ledger, association and independently measured transport reachability, RF and approved alternate NG context. |
| Xn and NG preparation rejects | Explicit unsuccessful transaction outcome and preparation-stage cause. Success/reject/timeout/unresolved partition, access/command/path-switch stage separation, actual NG request/response. |
| Target admission | Rejection share excess for matched target/cohort, explicit resource cause with actual target utilization and independent RF, protocol and path controls. |
| Context incompatibility | Matched affected vs compatible feature/bearer population rejection fractions, actual unsupported context diagnostics and independent successful compatible opportunities. |
| Preparation timeout | Actual attempt, deadline, response and abort/capture timestamps; independently recorded target receive/response timings and clock/completeness. Corroboration currently implements the localized late-response branch; missing target timing stays unknown rather than guessed. |
| Relation asymmetry | Directed forward and reverse matched pair failure shares, actual relation/config differences, load, trajectory and RF slope controls. |

Mobility totals: **80/240** routes, 20/60 hypotheses, 61 calculator IDs. Overall **863/3,671 (23.5%)**, 212/914 complete hypotheses and 574 calculator IDs. Sixteen digest-pinned synthetic scenarios include ten new, two earlier, normal DL/UL, incomplete and missing observation completeness. Tests validate exact prior pins and fail closed on impossible stage counts or missing inputs.

```sh
python scripts/build_mobility_calculation.py --release 49 --check
python scripts/build_mobility_calculation.py --release 49 --expand xn-prep-reject --output /tmp/aiku-xn.json
aiku calculate-evidence --definition examples/evidence-calculation-v049/definition.json --snapshot /tmp/aiku-xn.json --overlay examples/evidence-calculation-v049/overlay.json --request examples/evidence-calculation-v049/request-dl.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```

These are synthetic prequalified normalized observations, not native vendor fields, production thresholds, network actions or causal proof.
