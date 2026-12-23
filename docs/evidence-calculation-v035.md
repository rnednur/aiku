# v0.35 — NR UL spatial, sounding, timing and connectivity evidence

This release implements 41 additional exact routes across ten existing UL throughput knowledge units, using 20 additional allowlisted operations. UL coverage is 120/203 (59.1%) and 27/48 full units, with 63 UL calculator identities and 17 source families. DL remains 140/140; combined coverage is 260/3,671 (7.1%) and 61/914 complete units (137 calculator identities). Coverage counts describe code implementation, not diagnostic accuracy, physical observability or deployment readiness.

Definition version 0.8.0 retains all 79 previous target/capability/route/predicate/calculator pins, all previous criteria and field types, with separate UL direction enforcement. The new snapshot schema permits 224 typed fields per source bin (maximum actual 173); previous schemas remain unchanged. No logical evidence contracts or pack versions are changed. New sound and beam source families are existing pinned logical sources, not physical vendor interfaces. Bulk snapshots use compact JSON and remain reproducible.

## New mechanisms

| Unit | Distinct calculations (plus exact common symptom and demand/backlog routes) |
|---|---|
| SRS quality | Expected/usable/degraded/confirmed-missing distinct SRS outcomes; SRS-derived prediction discrepancy versus actual gNB PUSCH SINR. |
| Channel aging | Change in normalized matched UL channel similarity at identical estimate-pair lag; applied early/late estimate age versus actual prediction error or first-decoding outcome. |
| Pathloss reference | Actual selected reference loss-change disparity from calibrated relevant serving-link loss-change; reference-conditioned TX residual or SINR impairment with matched demand/interference. |
| UL rank | Actual scheduled layers below verified viable supported envelope; independently observed candidate additional-layer spatial-channel quality. |
| PUSCH repetition | Actual configured repetitions by distinct payload and additional occasion count; useful payload per total allocation decomposition controlling actual HARQ. |
| Timing alignment | Absolute calibrated arrival timing error beyond approved envelope or verified applicable alignment expiry; excess failures on verified issued grants in abnormal vs normal timing strata. |
| Narrow UL BWP | Actual effective BWP width below supported intended comparison; actual bandwidth-limited grants with independently observed backlog, quality and effective TX power headroom. |
| UL CA inactive | Supported intended additional carrier actual unavailable exposure; actual new-payload contribution deficit versus independently expected positive rate during matched backlog. |
| UL CA unsupported | Complete actual capability explicitly lacks requested combination; reference observed additional carrier contribution depends on that capability. |
| UE capability | Qualified required reference feature vector exceeding actual negotiated capability; matched supported/lacking capability cohort rate gap versus observed affected-rate decline. |

## Normalization, accounting and interpretation

**Sounding and channel age.** Expected SRS opportunities must be independently decoded from applicable effective configuration and reconciled to the actual eligible expected occasion population. Partition into usable, degraded, confirmed missing and unresolved; unresolved must be zero. Missing capture is not a missing SRS. SRS power alone is not PUSCH SINR: require an independently calibrated, timestamped applicable sounding-derived PUSCH prediction and actual comparable received observations. Per occasion absolute error is measured against a declared threshold. For channel variation compare medians of 1 − normalized magnitude similarity on qualified actual UL channel-estimate pairs at the same lag, not time-averaged raw signal dBm. Estimate aging pairs actual applied early/late estimate-to-transmission delay and prediction/received SINR observations on disjoint matched format/layer/resource/interference strata. First-transmission accounting explicitly separates DTX and unresolved outcomes and reconciles error-vector support to actual transmitted first outcomes. A delayed timestamp alone does not prove that the scheduler applied an old estimate.

**Pathloss reference.** Verify actual selected reference identity against independently observed power evidence, calibrated relevant serving-link change and measurement convention (not DL RSRP interpreted as UL loss). Evaluate paired difference in loss changes. A selection-conditioned comparison requires actual distinct selected reference identities in independently matched strata, independent effective TX expectation, matched RF context and comparable actual demand/interference. Detect worsening absolute power residual or receive SINR, not causation or a recommended reference change.

**Spatial rank.** Reconcile actual scheduled, independently verified viable and effective supported layer bounds for the exact configuration. A separate actual sounding/beam observation compares supported candidate layer count, currently used count and the calibrated minimum SINR across candidate layers. Device advertised maximum alone cannot prove additional usable layers. The independent spatial channel assessment is an input; no eigenvalue/channel reconstruction, beam or precoder selection is implemented.

**Repetition.** Reconcile eligible distinct payload groups and actual groups with configured repetition plus independently counted additional repetition occasions; configured repetition is not a HARQ retransmission or first transmission. An independently qualified allocation partition separates new/first, HARQ, additional repetition and other resolved resources. Compare repetition share and unique bytes per total resource against baseline. Require stable non-repetition payload efficiency and retransmission share among non-repetition resources. This describes accounting alignment, not a guarantee removing repetitions increases goodput.

**Timing.** Use calibrated absolute receiver arrival residual, an independently applicable approved limit, conservative uncertainty and actual resolved alignment expiry for the relevant timing context. Unless expiry independently establishes abnormal status, measurements whose uncertainty straddles the limit are unknown. Compare confirmed failed decoding plus verified missing PUSCH on distinct actually issued relevant grants between independently qualified abnormal/normal timing strata, including complete follow-up and independently matched format/resources and grant presence. Missing decode is not inferred from absent trace or absent grant; this is not a timing-advance optimization.

**Bandwidth part.** The matched actual active usable width must reconcile with effective configured width and supported intended width; eligible numerology and overhead are upstream qualifications. This is usable allocated PRBs, not configured carrier bandwidth. Actual allocation saturation is conditioned on matched known sustained new-data backlog, calibrated received quality and independently measured applicable effective power margin. Stale PHR or nominal device power class does not establish available power.

**Carrier state and capability.** Resolve the exact intended additional UL carrier and capability combination consistently across source records. Unavailability concerns actual confirmed inactive/unschedulable exposure, not a static configured state alone. Independent positive expected useful-payload contribution, observed distinct useful contribution and matched actual eligible backlogged exposure are required; complete observed zero is distinct from missing capture. Explicit unsupported capability is not equivalent to an intended supported inactive carrier. Complete decoded capability must establish lack of exact combination/feature support. The reference must explicitly depend on this combination, which is actually supported and contributes distinct useful bytes for the matched alternate cohort. No nominal carrier aggregation speed multiplier is applied.

**UE capability cohort.** Reference and actual negotiated capability vectors share an explicit ordered convention (usable bandwidth PRBs, layers, modulation order, binary applicable feature support), exact combination and reference requirements. The numeric bounds validate normalized observations, not per-release capability decoding. The matched supported/lacking-cohort comparison requires comparable RF, independently reconciled eligible active time and sustained matched backlog, and a feature-specific independent cohort comparator. The lacking cohort rate must reproduce the scoped affected rate within tolerance. Compare the descriptive rate gap to observed affected decline; the ratio may exceed one, and is not causal attribution or a guaranteed benefit. No physical throughput formula or vendor feature table is implemented.

## Example criteria and fixtures

The [definition](../examples/evidence-calculation-v035/definition.json) includes invented example criteria: 20% poor/missing SRS, 3 dB prediction error, 0.2 variation increase at identical lag, 10 ms applied estimate-age gap, 4 dB selected-reference disparity, 5 dB candidate-layer minimum quality, 20 percentage-point repetition resource share increase, 0.5 microsecond maximum timing measurement uncertainty, 15 percentage-point abnormal timing outcome excess, 25% BWP width deficit, 90% width use, 3 dB TX margin, 60% unavailable intended additional carrier exposure, 10% maximum contribution ratio and 50% device cohort gap portion. These are illustrative synthetic comparisons, not standardized timers or recommended deployment policies.

The 10 isolated impairment fixtures each fully support only its named hypothesis; the normal fixture supports no full hypothesis. The incomplete fixture deliberately omits sound/beam/capability/sync/HARQ sources and yields 27 unknowns, with no fully supported hypothesis. See [expected states](../examples/evidence-calculation-v035/expected-summary.json). Exact context, uniqueness of per-bin lineage, quality, scope, typed unit, denominator and partition consistency are enforced; underlying measurement identity, timing, applicability, calibration and joins must already be independently qualified.

Public standards background: [TS 138 321 V17.1.0](https://www.etsi.org/deliver/etsi_ts/138300_138399/138321/17.01.00_60/ts_138321v170100p.pdf) for MAC time-alignment procedures and [TS 138 306 V19.2.0](https://www.etsi.org/deliver/etsi_ts/138300_138399/138306/19.02.00_60/ts_138306v190200p.pdf) for UE radio-access capability signaling. Applicable release-specific protocol definitions and actual data qualification remain upstream; all previous pack provenance is retained.

```sh
python scripts/build_ul_calculation_v035.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v035/definition.json \
 --snapshot examples/evidence-calculation-v035/ul-ca-inactive.json \
 --overlay examples/evidence-calculation-v035/overlay.json \
 --request examples/evidence-calculation-v035/request.json \
 --pack knowledge/packs/nr-ul-throughput \
 --bindings examples/evidence-bindings/nr-ul-throughput-v023-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.9.yaml
```

The report returns 120 typed traces and review-only replay. Collection and execution authorization are false; no raw data access, real network queries, parameter changes or operation are implemented. Next UL phases can cover receiver-branch loss, supplementary uplink, secondary leg, configured-grant and monitoring gaps, handover, bearer-layer reliability and remaining transport/application/policy artifacts.
