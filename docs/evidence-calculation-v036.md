# v0.36: qualified UL receiver, control and temporal evidence

This release extends the synthetic evidence calculator family to definition 0.9.0 while retaining all v0.33–v0.35 targets, calculator IDs, versions, criteria and route pins. It changes no knowledge unit, vendor contract or intervention policy. It adds 37 routes, 18 calculation identities, two additional logical source families (asset and mobility), and nine fully calculable UL hypotheses.

| UL hypothesis | e1 | e2 |
|---|---|---|
| Receiver branch | Independently calibrated relative branch disparity with exact numeric sample reconciliation | Matched actual combining-gain degradation plus confirmed decode-outcome excess |
| Supplementary uplink | Confirmed intended, supported and applicable SUL non-use | Actual matched selected/alternate UL path delivery, calibrated SINR and effective TX power margin |
| Secondary leg loss | Delivery gaps in verified leg-loss versus retained-leg observations | Independently reconciled prior distinct leg payload and uncompensated total payload drop |
| Configured grant | Confirmed unavailable/unusable occasions among independently eligible backlogged CG opportunities | Delivery gap excess in matched unavailable versus usable CG intervals including actual fallback |
| PDCCH pressure | Confirmed suitable candidate allocation failure under actual relevant control-resource occupancy | Grant deferral excess in matched scarce versus available control resources, sustained backlog and independently observed PRB headroom |
| DRX monitoring | Actual relevant monitoring unavailability during pending dynamic demand | Dynamic delivery gap excess versus restored-monitoring bursts with grant and queue-arrival differences accounted for |
| Measurement gap | Confirmed actual applicable overlap with otherwise usable serving UL opportunity | Delivery gap excess in matched backlogged actual gap versus non-gap intervals |
| Mobility interruption | Actual verified procedure-conditioned missing opportunity excess | Relative unique payload rate deficit in matched equal-duration backlogged interruption windows |
| HARQ process stall | Confirmed all applicable processes occupied with independent new data demand | New-data deferral excess in matched unavailable versus usable process strata |

Every exact evidence route uses its contracted sources. Where only observed outcomes are available, each source independently supplies/reconciles its eligible population; the designated outcome source supplies the disjoint adverse, other resolved and unresolved counts. Comparison strata must be disjoint, matched and independently qualified upstream, with complete follow-up. An upstream qualification is not computed by this implementation: in particular CG fallback exclusion, actual DRX monitoring eligibility, candidate scarcity, measurement-gap applicability, HARQ process identity/state, temporal joins, and calibration must be established before normalization. The engine verifies count partitions, sample support, exact measurement context, unique aligned lineage, scope, quality, units and comparison arithmetic. Unresolved observations, mismatched denominators, missing fields and contradictory partitions yield unknown, not refuted. An evaluated non-material effect may be refuted. A supported predicate is descriptive evidence, not causal proof.

Branch disparity numeric samples independently verify the adverse partition against the illustrative criterion. Combining and SUL comparisons additionally reconcile paired actual RF sample counts; the alternative path must have improved SINR without a worse actual effective TX margin. This does not predict the outcome of changing carrier selection, nor use DL signal strength as a proxy for UL. The leg calculation requires identical independently reconciled secondary and surviving payload partitions, stable exact path identity, matched positive exposure and complete deduplication; it measures uncompensated loss, not a recommendation to change bearers. Mobility payload comparison uses equal matched exposure and positive reference delivery; actual observed zero is distinct from missing trace.

## Synthetic criteria and scenarios

The [definition](../examples/evidence-calculation-v036/definition.json) adds invented criteria: 30% adverse share, 20 percentage-point matched adverse excess, 30% relative mobility payload rate drop, 20% prior secondary-leg contribution, 50% uncompensated prior leg contribution, 4 dB branch disparity and 3 dB matched receive-quality difference. None are recommended production thresholds or standardized protocol timers. The sample populations are intentionally manufactured; the standard provenance in existing UL knowledge units remains unchanged. Actual applicable protocol release and vendor/operator definitions must be established independently.

Nine isolated impairments, a normal case and an incomplete case are checked against [expected states](../examples/evidence-calculation-v036/expected-summary.json). Each impairment fully supports only its named hypothesis. The incomplete case omits asset, mobility, control, HARQ and path observations and yields 35 unknown predicates; it does not fully support any hypothesis. In the isolated impairments an inherited device-cohort comparison is unknown because the unrelated normal cohort rate does not reconcile with the impaired scoped rate. This is intentional, not a missing-to-false conversion.

Coverage: UL 157/203 required predicates (77.3%), 36/48 complete units, 81 calculator identities, 19 source families; DL 140/140, 34 complete units, 74 identities. Combined 297/3,671 predicates (8.1%), 70/914 complete units, 155 identities. Coverage counts implemented routes rather than physical network validation or percentage of use cases that can be automatically resolved in production.

```sh
python scripts/build_ul_calculation_v036.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v036/definition.json \
 --snapshot examples/evidence-calculation-v036/harq-process-stall.json \
 --overlay examples/evidence-calculation-v036/overlay.json \
 --request examples/evidence-calculation-v036/request.json \
 --pack knowledge/packs/nr-ul-throughput \
 --bindings examples/evidence-bindings/nr-ul-throughput-v023-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.9.yaml
```

The report produces 157 traces with review-only replay. Collection and execution authorization remain false. No real collection, vendor mapping, network change or autonomous actuation is implemented.
