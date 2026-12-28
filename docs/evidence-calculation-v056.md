# v0.56 — NR reliability: 5GS registration and NAS service access

Definition 0.29.0 adds 40 required routes and 30 calculator IDs across ten hypotheses. Reliability reaches **120/248 (48.4%)**, 30/62 complete hypotheses and 91 calculator IDs. Corpus: **1,143/3,671 (31.1%)**, 282/914 complete hypotheses and 785 distinct calculator IDs.

| Hypothesis | Evidence method |
|---|---|
| NAS delivery gap | Actual RRC completion and initial NAS transmission, applicable AMF receipt deadline and NGAP emission, explicit no reject and complete capture. |
| Identity procedure gap | Applicable identity request and response/validation-stage ledger; sample localizes missing response before authentication, without identity payloads. |
| Authentication reject | Explicit qualified authentication failure, matched endpoint/cause class metadata, confirmed delivery and separation from security activation. |
| Authentication timeout | Actual applicable authentication start, recorded response deadline and complete observation, absent response rather than explicit failure or alternate success. |
| NAS security failure | Required authentication context, actual NAS security command and explicit failure with matched status; separate AS and delivery failures. |
| Registration reject | Linked explicit rejection, corroborated applicable policy/cause metadata, distinguish affected registration cohort from generalized service outage. |
| Registration no accept | Confirmed receipt and processing, verified absent final response after applicable deadline, no explicit reject or alternate successful path. |
| Registration area restriction | Exposure-normalized failure difference for matched area, qualified applicable area rejection and policy, exclude radio restriction, congestion and intentional roaming behavior. |
| NAS backoff | Active demand, actual prior reject, applicable recorded wait interval and suppressed new NAS attempts, distinguish UAC/idle/capture gap. No timer bypass. |
| Service request reject | Qualified registered UE service request and explicit reject, resource/context corroboration; distinct from registration, paging or new session establishment. |

The synthetic examples model selected applicable branches, not all 5GS registration, identity, authentication or security variants. No subscriber identity, authentication challenge/response, credential or key material is required or supplied. Cause and policy interpretation must be provided by an authorized independently validated adapter. Anomaly, procedure gap and explicit reject are separate evidence types.

Synthetic scenarios are digest-pinned; each bounded branch uses independently qualified, scope-matched, complete transaction evidence with distinct pseudonymous sample IDs and applicable stage ledgers. Thresholds are illustrative, not vendor defaults. Missing, conflicting or impossible evidence stays unknown. No vendor mapping, live collection, credential inspection, control or execution is authorized.

```sh
python scripts/build_reliability_calculation.py --release 56 --check
python scripts/build_reliability_calculation.py --release 56 --expand nas-delivery-gap --output /tmp/aiku-rel-56.json
aiku calculate-evidence --definition examples/evidence-calculation-v056/definition.json --snapshot /tmp/aiku-rel-56.json --overlay examples/evidence-calculation-v056/overlay.json --request examples/evidence-calculation-v056/request-dl.json --pack knowledge/packs/nr-reliability --bindings examples/evidence-bindings/nr-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
