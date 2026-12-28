# v0.52 — NR mobility: idle, inter-system and conditional mobility

Definition 0.25.0 adds 40 required routes and 30 calculator IDs across ten hypotheses, preserving prior targets and criteria. Mobility reaches **200/240 (83.3%)**, 50/60 complete hypotheses and 151 calculator IDs. Corpus: **983/3,671 (26.8%)**, 242/914 complete hypotheses and 664 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Idle reselection | Actual idle state and eligible alternative; qualified configured rank and sustained dwell, explicit access/capability/priority. |
| Idle inter-frequency | Distinct frequency identities, observed viable target, complete required-search opportunity ledger and actual idle rather than connected gap state. |
| Inter-frequency execution | Received command, distinct frequencies, conserved attempt/acquisition/access/completion stages, target RF and independent report/admission/capability. |
| Inter-RAT measurement | Explicit NR/EUTRA context, qualified target and timely report opportunities; applicable report, policy, availability and capability evidence. |
| Inter-RAT procedure | Actual eligible NR/EUTRA handover and packet opportunity, explicit core rejection, separate classified handover/redirection/fallback/reselection denominators. |
| Capability mismatch | Matched cohort completion deficit, independently decoded required/supported feature sets, comparable offered traffic and radio conditions. |
| Conditional no execution | Prepared and stored candidate, condition duration and validity window, explicit no execution/removal with source impairment and service gap. |
| Conditional execution failure | Actual stored candidate execution, qualified acquisition deadline and failed target access; distinct from never executed, expired/removed or unrelated source failure. |
| SCG change failure | Secondary leg explicitly distinct from master, observed attempt, failed secondary access and stable master; no intended release or primary failure. |
| SCG recovery | Repeated failures and conserved recovery stages, user-plane delivery deficit and per-leg accounting, active demand and exclusion of intentional release or master HO failure. |

The capability branch assumes counts of **distinct applicable required features satisfied**, not total advertised UE features. Idle target viability uses pre-qualified applicable ranking/priority observations, not a universal S-criterion calculator. The CHO and SCG branches require explicitly applicable, complete stage capture; other failure branches require validated evidence extensions.

Sixteen digest-pinned scenarios exercise the ten added mechanisms, earlier hypotheses, normal DL/UL, and incomplete/missing observations. The rules describe bounded, qualified synthetic branches, not exhaustive diagnoses or vendor-calibrated thresholds. Missing or contradictory data remain unknown. No vendor or internal mapping, production collection, control or execution is authorized.

```sh
python scripts/build_mobility_calculation.py --release 52 --check
python scripts/build_mobility_calculation.py --release 52 --expand idle-reselection --output /tmp/aiku-mob-52.json
aiku calculate-evidence --definition examples/evidence-calculation-v052/definition.json --snapshot /tmp/aiku-mob-52.json --overlay examples/evidence-calculation-v052/overlay.json --request examples/evidence-calculation-v052/request-dl.json --pack knowledge/packs/nr-mobility --bindings examples/evidence-bindings/nr-mobility-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
