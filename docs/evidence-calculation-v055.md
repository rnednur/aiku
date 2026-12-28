# v0.55 — NR reliability: RRC context, paging and control-plane reachability

Definition 0.28.0 adds 40 required routes and 30 calculator IDs across ten hypotheses. Reliability reaches **80/248 (32.3%)**, 20/62 complete hypotheses and 61 calculator IDs. Corpus: **1,103/3,671 (30.0%)**, 272/914 complete hypotheses and 755 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| RRCSetup undelivered | Matched request, actual sent setup/absent receipt, independent DL delivery and RF, no explicit reject or later completion. |
| RRCSetupComplete missing | Confirmed setup receipt, complete capture through applicable completion deadline, UL/transport stage accounting, no NAS inference from incomplete RRC. |
| RRC setup timeout | Actual applicable T300 expiry linked to configured duration and observed start, no setup or reject, distinguish deferred/new attempts. |
| Resume reject | Explicit inactive-state resume rejection, matched context, pressure and policy corroboration; separate setup fallback and T319 expiry. |
| Resume timeout | Actual T319 expiry, matched request and context retrieval progression, no explicit reject or fallback; complete endpoint capture. |
| Resume fallback | Actual RRCSetup following resume, unavailable retrieved context, separate successful service restoration from impaired fallback. |
| Idle paging gap | Qualified incoming intent and NGAP/radio paging ledger, UE reception gap, scope and RF, exclude departed UE/capture gap. |
| Inactive paging gap | Applicable RAN paging and eligible resume ledger, context ownership, actual monitoring opportunities separate from core idle paging and other-cell resume. |
| AS security failure | Applicable command and explicit failure, satisfied required-feature counts and matched context, independent delivery/AS-NAS separation. No key inspection. |
| F1 context failure | Actual matched CU/DU request and explicit failure, resource and compatibility context, split architecture verified, distinct from NG failure. |

T300/T319 branches are bounded to verified timer expiry with no corresponding terminal response; the rules never recommend changing timers. The setup-complete deadline is explicitly supplied by the applicable observation contract, not inferred from T300. Security and F1 resource branches illustrate qualified outcomes, not exhaustive underlying causes.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 55 --check
python scripts/build_reliability_calculation.py --release 55 --expand rrc-setup-undelivered --output /tmp/aiku-rel-55.json
aiku calculate-evidence --definition examples/evidence-calculation-v055/definition.json --snapshot /tmp/aiku-rel-55.json --overlay examples/evidence-calculation-v055/overlay.json --request examples/evidence-calculation-v055/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
