# v0.50 — NR mobility: execution stages and service continuity

Definition 0.23.0 adds 40 required routes and 30 calculator IDs over ten more hypotheses, preserving all v0.48/v0.49 target and calculator pins. Mobility reaches **120/240 required routes (50%)**, 30/60 hypotheses and 91 calculator IDs. Across the corpus, 903/3,671 routes (24.6%), 222/914 complete hypotheses and 604 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Source command loss | Prepared target, actual sent/received command, matched deadline and complete capture through deadline, independent signaling delivery and source link context. |
| Target synchronization failure | Actual command receipt, monitored acquisition opportunities and independently measured target quality, identity and absence of downstream random-access opportunity. |
| Target RACH failure | Actual synchronization and a qualified applicable four-step contention-based access ledger: attempted, preamble, response, message 3 and resolved contention. Stage counts conserve; distinguish completion from later RRC. |
| RACH contention | Eligible attempt and completion fractions against matched reference, actual occupied/available opportunities, resolved collision or repeated-access observations and independent applicable UL quality. |
| Target UL limitation | Independently usable DL, synchronized attempted UL access, actual UE transmit margin and PHR, actual target receive quality, valid resource and calibrated interference comparison. The positive fixture is scoped UL. |
| T304 expiry | Actual reported expiry, command-linked configured duration and ordered complete/expiry times; actual control, synchronization and access-stage outcomes. The sample specifically demonstrates a qualified access-stage failure, not all timer-expiry subtypes. |
| Completion loss | Actual successful access, sent completion and missing/late matched receipt after applicable deadline, independently complete trace and path-switch stage separation; explicit target context rejection is not equated to delivery loss. |
| Path switch failure | Radio completion, actual positive packet opportunity and delivery gap, applicable attempted path establishment with explicit core rejection, bounded transport timing and independently active demand. |
| Forwarding gap | Conserved expected/delivered/lost packet ledger and reordering subset, actual forwarding/retained-buffer accounting, qualified radio/RLC and demand context. No loss inferred from missing trace. |
| Radio interruption | Actual elapsed user-plane gap around successful mobility, measured overlap with radio-stage interval, active demand and separate forwarding, transport and path delay observations. |

Sixteen scenarios cover ten new mechanisms, two older hypotheses, normal DL/UL and missing/incomplete data. One full representative snapshot is stored; the manifest pins all expanded scenarios. The calculation limits are illustrative synthetic thresholds. RACH four-step contention mode is explicit; applicable unsupported access modes remain unknown. Other access modes, synchronization failure without low measured quality, and other T304/path-switch failure branches require additional validated normalized evidence and extensions, not invented measurements.

```sh
python scripts/build_mobility_calculation.py --release 50 --check
python scripts/build_mobility_calculation.py --release 50 --expand target-ul-limited --output /tmp/aiku-mob-ul.json
aiku calculate-evidence --definition examples/evidence-calculation-v050/definition.json --snapshot /tmp/aiku-mob-ul.json --overlay examples/evidence-calculation-v050/overlay.json --request examples/evidence-calculation-v050/request-ul.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```

No source collection, vendor mapping, control or autonomous execution is supplied. Next remaining mobility groups: too-late, too-early and wrong-cell handovers, ping-pong, dominance, RLF and recovery; then idle/inter-frequency/inter-RAT, conditional and secondary-leg mobility, trajectory, steering, boundary and evidence-quality hypotheses.
