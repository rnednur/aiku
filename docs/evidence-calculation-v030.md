# v0.30 — Deterministic radio features and connectivity evidence

This release adds **33 exact required predicates and 18 operations** to the v0.29 engine. Implementation coverage is now **82/140 required NR DL throughput predicates (58.6%), 20/34 complete DL units, and 82/3,671 predicates across the full draft corpus (2.2%)**. The 45 allowlisted operations use 17 normalized source families (14 prior families plus capability, beam and mobility). All 914 units and 3,671 logical routes are unchanged.

The [v0.30 definition](../examples/evidence-calculation-v030/definition.json) is version 0.3.0. All 49 previous exact target, unit/predicate, capability, route and calculator pins remain unchanged. The older v0.1.0 and v0.2.0 calculation definitions and snapshots still run without changes. The new snapshot schema only enlarges the per-bin typed-field capacity from 25 to 64 for the expanded source families; the other schema bounds and strict, per-family field validation remain. New calculator versions start at 0.1.0. See the [v0.28 pipeline](evidence-calculation-v028.md) and [v0.29 extension](evidence-calculation-v029.md) for exact scope, typed-result/replay, source digest and conservative unknown semantics.

## Eight new complete units

| Unit | New calculations |
|---|---|
| Low rank | `rank_low`: actual scheduled PDSCH layer median falls below qualified expected layers and matched reference. `ri_low`: independently observed RI median drops. `ue_layers_supported`: decoded applicable UE and effective configuration support expected DL layers. |
| Beam quality | `beam_switch_cluster`: rate-impairment fraction among actual data-beam switch/recovery intervals minus the comparable non-event fraction. `beam_quality_disparity`: median paired alternate-minus-serving dB quality difference rises and serving median declines, with a genuinely better alternate. |
| Stale CSI | `csi_report_stale`: median actual applied CSI age rises above the illustrative freshness envelope. `channel_fast_change`: median absolute paired channel change in dB increases for a fixed lag, calibrated metric and matched stratum. Reuses v0.29 initial-transmission decode BLER. |
| Narrow active BWP | `active_bwp_narrow`: fraction of eligible bins with materially reduced active/expected PRB width under the same numerology and applicable UE capability. `wide_bwp_configured`: qualified compatible configured BWP wider than effective active BWP and reaching the expected width. |
| SCell inactive | `scell_configured`: actual eligible configured SCell plus compatible UE combo. `scell_inactive`: actual deactivated/dormant time per eligible backlogged bearer-time, not mere non-scheduling. `scell_coverage_good`: candidate carrier RSRP and SINR medians meeting illustrative floors and matched-reference limits. |
| Unsupported CA combination | `ca_combo_unsupported`: explicitly absent desired combination in completely qualified applicable capability exchange. `ca_device_cohort_specific`: target-vs-disjoint-stable-peer relative goodput decline, with independent spatial matching, exact same-cell/service/RF/load definitions and distinct feature cohorts. |
| Negotiated device capability | `device_cap_ceiling_low`: simplified, simultaneously applicable configured/negotiated feature-envelope rate comparison. `device_cohort_specific`: same normalized cohort contrast without adding an unpinned spatial-source dependency. |
| Secondary leg loss | `scg_failure_align`: fraction of eligible intervals with independent same-bearer ordered SCG event, actual path loss and rate decline, reconciled with nonduplicated leg payload and total goodput decline. `dual_connectivity_configured`: compatible prior UE and DC configuration with actual prior secondary path delivery. |

These also reuse goodput, demand and BLER from earlier families where the exact logical predicate route permits. The two cohort-specific operations share arithmetic, but have different exact source dependencies (the CA route additionally requires spatial), so the output of one may not blindly substitute for the other.

## Calculation and applicability boundaries

- **Rank:** Layer and report histograms are eight ordinal bins (1–8); reconcile counts with separately qualified opportunity denominators. Scheduled layers are not RI and missing RI is never counted as low rank. Approved expected reference, applicable capability and actual effective serving configuration are separate inputs. A device limit is not diagnosed as poor propagation.
- **Beam:** Conditional rate-impairment fractions are computed over distinct eligible event/non-event intervals, not event counts alone. Both groups must have sample support. The paired quality criterion requires a same-UE/time actual PDSCH beam association, viable alternate, comparable calibrated dB measurement, matched location and unique per-bin lineage. It is not a comparison between arbitrary SSB and CSI-RS metrics. Independent upstream qualification is required and cannot be verified by these aggregate calculations. Association is not causation.
- **CSI:** Timestamps must share an explicitly pinned age origin (measurement or report), clock basis and actual applied CSI-to-scheduling association, with complete samples and distinct lineage. Channel variation uses a fixed positive sample lag; it is not a Doppler-speed estimate or channel coherence-time model. Missing, censored or unmatched CSI reports are unknown, not stale. The example freshness envelope is a fixture criterion, not a standard or network policy.
- **BWP and CA:** Same numerology and scope are independently qualified. Actual active BWP is reconciled with effective configuration. A configured wider BWP must be explicitly eligible and supported; configured carrier bandwidth alone is insufficient. For SCell time, inactive and scheduled exposures must be disjoint subsets of actual eligible backlog, with consistency of observed payload. Reference signal observations must match the candidate carrier and both power and quality must meet the fixture's reference/floor criteria. Neither RSRP nor SINR guarantees scheduling or data delivery.
- **Capabilities:** Complete exact feature-set decoding and simultaneous feature eligibility are external requirements. An incomplete report does not establish a missing combination. Target/peer goodput uses the same payload/time boundary and independent disjoint comparator qualification (including same-cell/RF/load/service context); unstable matched peer baseline/current goodput leaves the cohort comparison unknown. The device-ceiling calculation is deliberately a simplified normalized rate-envelope model, not the standardized peak-rate formula, not a physical capacity forecast, and not guaranteed achievable goodput:

  For each carrier in the same independently reconciled ordered carrier vector, compute effective PRBs = min(capability PRBs, configured PRBs) and effective layers = min(capability layers, configured layers). Multiply those by qualified data RE per PRB-second, applicable modulation bits per symbol, and code-rate ceiling (integer parts per thousand / 1,000), sum across simultaneously eligible carriers, and divide by 1,000,000 to give Mbit/s. Then compare target-to-peer relative deficit. A zero supported/configured PRB value denotes known disabled/unavailable carrier, not a missing value; zero effective PRBs contribute zero. Missing, inconsistent, unqualified or dimensionally incompatible vectors are unknown. No report decoding, actual TBS computation, overhead inference, independent feature-combination feasibility solver or joint scheduler simulation is implemented.
- **Secondary leg:** Secondary cell under CA and secondary DC bearer path are distinct. Explicit effective prior DC configuration and distinct unique payload contribution are needed. A reported release without independently reconciled ordered actual path loss and rate event cannot support the alignment predicate. The aggregate fixture cannot independently prove raw event temporal ordering or identify a unique cause. Actual path restoration, split bearer reconstruction and compensation must be evaluated separately.

All criteria and field identities are synthetic illustrative values, chosen for testability (for example, the invented CSI age median limit is 15 ms, the normalized BWP deficit threshold is 25%, and the illustrative device envelope deficit is 25%). They are not 3GPP-mandated or vendor/operator recommendations. Real deployment requires authorized source-native mappings, correctly dimensioned data, independent comparator/lineage qualification, calibrated criteria, validation and governance. Missing or unqualified evidence affects only calculations requiring it; structural invalid data or drifting exact pins rejects the request. No query, probe, collection or network operation is executed or authorized.

## Scenario checks

| Synthetic scenario | All required predicates supported |
|---|---|
| [Low rank](../examples/evidence-calculation-v030/low-rank.json) | Low rank |
| [Beam quality](../examples/evidence-calculation-v030/beam-quality.json) | Beam quality |
| [Stale CSI](../examples/evidence-calculation-v030/stale-csi.json) | Stale CSI |
| [Narrow BWP](../examples/evidence-calculation-v030/narrow-bwp.json) | Narrow BWP |
| [SCell inactive](../examples/evidence-calculation-v030/scell-inactive.json) | SCell inactive |
| [CA limited](../examples/evidence-calculation-v030/ca-limited.json) | Unsupported CA combination and device capability |
| [Device limited](../examples/evidence-calculation-v030/device-limited.json) | Device capability |
| [Secondary leg loss](../examples/evidence-calculation-v030/secondary-leg-loss.json) | Secondary leg loss |
| [Incomplete](../examples/evidence-calculation-v030/incomplete.json) | None; missing capability, beam and mobility sources plus unmatched comparisons leave 14 predicates unknown |

These synthetic outcomes are assertions against the fixed illustrative criteria, not unique diagnoses. See the [expected summary](../examples/evidence-calculation-v030/expected-summary.json) for every predicate, and the [fixture generator](../scripts/build_dl_calculation_v030.py) for readable source of the compact machine-readable snapshots.

## Run locally

After installing the package:

```sh
python scripts/build_dl_calculation_v028.py --check
python scripts/build_dl_calculation_v029.py --check
python scripts/build_dl_calculation_v030.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation-v030/definition.json \
  --snapshot examples/evidence-calculation-v030/low-rank.json \
  --overlay examples/evidence-calculation-v030/overlay.json \
  --request examples/evidence-calculation-v030/request.json \
  --pack knowledge/packs/nr-dl-throughput \
  --bindings examples/evidence-bindings/nr-dl-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
```

The 82 typed results and exact rational calculation traces are provided in the existing review-only replay report. No proprietary data, field diagnostic accuracy, operational authorization or deployed system readiness is claimed.
