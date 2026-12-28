# v0.54 — NR reliability: initial access and RRC establishment

Definition 0.27.0 adds 40 required routes and 31 calculator IDs across ten hypotheses. Reliability reaches **40/248 (16.1%)**, 10/62 complete hypotheses and 31 calculator IDs. Corpus: **1,063/3,671 (29.0%)**, 262/914 complete hypotheses and 725 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| Cell barred | Detected cell and qualified access intent, no initiation, decoded applicable barring and eligible UE, exclude planned restriction, unsupported band and wrong identity. |
| UAC deferral | Conserved intent/initiation/deferral observations, applicable access category and actual broadcast barring decision, separate reject wait and absent demand. |
| System information gap | Required scheduled SI not acquired, independently observed transmission/quality; complete inventory and correct mode. On-demand behavior requires its own validated branch. |
| Preamble undetected | Four-step attempt/detection counts, actual beam and receiver quality, matching opportunity, collision and trace qualification. |
| Response undelivered | Conserved detected/scheduled/sent/received response counts, explicit response identity matched and complete trace. |
| Msg3 incomplete | Received RAR, grant, actual UL transmission and failed decoding, separate subsequent contention resolution. |
| Contention unresolved | Decoded Msg3, actual contention resolution transmission and UE reception, correct identity and DL collection. |
| Two-step incomplete | Conserved applicable MsgA/MsgB/direct success/fallback success/failure ledger; sample specifies MsgB gap, not successful fallback or four-step failure. |
| RRC request unseen | Actual sent setup request and verified absent endpoint receipt after access, no deferral/rejection and complete collection. |
| RRC reject | Actual matched explicit reject, independently qualified load/policy evidence and wait interval, successful access distinct from rejection. Load is corroboration, not proof of cause. |

A reliability symptom compares distinct qualified availability and service adverse/eligible counts to a matched approved baseline. Procedure identities are pseudonymous and unique within each phase. Separate checks distinguish explicit absence within capture from missing data.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 54 --check
python scripts/build_reliability_calculation.py --release 54 --expand cell-barred --output /tmp/aiku-rel-54.json
aiku calculate-evidence --definition examples/evidence-calculation-v054/definition.json --snapshot /tmp/aiku-rel-54.json --overlay examples/evidence-calculation-v054/overlay.json --request examples/evidence-calculation-v054/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
