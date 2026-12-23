# v0.34 — Advanced NR uplink radio evidence

Forty-three additional exact predicate routes and 20 allowlisted operations cover nine existing NR UL units. The UL family implements 79/203 predicates (38.9%) and 17/48 full units with 43 calculator identities using 15 normalized source families. DL remains 140/140; combined deterministic coverage is 219/3,671 (6.0%) across 51 complete units out of 914 (117 direction-specific calculator identities). Logical binding coverage and the existing knowledge pack releases are unchanged.

The definition family is 0.7.0. The exact prior 36 target/route/predicate/calculator/capability pins and all previous criteria and field types are retained, with independent UL direction enforcement. The new snapshot schema increases the per-bin typed field capacity to 160 (largest actual source has 122 fields); it retains the earlier schemas and exact source/field, type, scope, time and provenance checks. Fixture snapshots use compact JSON; the builder, overlay, definition and expected summary remain readable.

## Advanced evidence

| Unit | Additional operations |
|---|---|
| `nr.ul.high-pathloss` | `ul_pathloss_elevated`: matched corrected TX minus desired RX link-budget loss in dB. `ul_spatial_loss_reproducible`: repeated independently matched location/beam receive-power decline, matched actual TX, interference and frequency resource width. |
| `nr.ul.power-control-bias` | `ul_power_residual`: actual minus independently approved effective power expectation with qualified actual ceiling, pathloss and allocation. `ul_power_control_alignment`: same-occasion power and receive-SINR deviations with independently matched interference, exact Pearson sign and squared correlation. |
| `nr.ul.power-backoff` | `ul_configured_max_reduced`: authorized effective maximum versus qualified nominal comparator. `ul_backoff_config_match`: applicable documented reduction envelope and independently excluded other limits. Reuses qualified actual PHR. |
| `nr.ul.power-sharing` | `ul_concurrent_tx`: independently reconciled actual simultaneous relevant UE transmissions. `ul_per_leg_power_drop`: paired effective-leg power or useful-rate decline during actual overlap versus matched disjoint non-overlap. Reuses qualified actual PHR. |
| `nr.ul.aggressive-mcs` | `ul_mcs_high_for_context`: actual valid decoded table index and TBS/resource above independent approved envelope. `ul_format_loss_alignment`: excessive actual first-transmission failed-decoding share in verified affected format versus matched alternative. Reuses first-TX BLER. |
| `nr.ul.conservative-mcs` | `ul_mcs_low_for_context`: valid selected index and TBS/resource below independently approved supported envelope. `ul_payload_per_resource_low`: distinct useful bytes per resource under matched retransmission/repetition, layer and overhead context. `ul_rx_quality_stable`: matched receive median stability. `ul_first_tx_bler_normal`: independently sufficient absolute normal BLER and baseline stability. |
| `nr.ul.ul-slot-scarcity` | `ul_symbol_opportunities_low`: actual usable UL symbols below approved expected symbols on same candidate grid. `ul_time_scarcity_align`: matched actual opportunity/time and useful-rate reduction with backlog and stable payload per opportunity. |
| `nr.ul.crosslink` | `ul_crosslink_overlap`: independently reconciled actual victim-UL/aggressor-DL time-frequency intersection, plausible coupling and uncertainty-bounded clock alignment. `ul_crosslink_pattern`: interference difference in matched actual overlap vs non-overlap observations. Reuses actual received PUSCH SINR. |
| `nr.ul.power-headroom-stale` | `ul_phr_stale`: actual report used predates relevant known context change beyond uncertainty or known inapplicability. `ul_phr_disagreement`: fresh, actual comparable superseding report materially contradicts old report. |

Each unit also evaluates the exact shared UL useful-throughput symptom and independently qualified sustained demand. A shared calculator is reused only on identical metrics and exact source sets. There are no changes to the previously released UL or DL logical contracts.

## Qualification and arithmetic

### Link budget and power control

Link-budget TX and desired RX must be calibrated to the same reference convention, including independently resolved antenna/reference-plane corrections; no direct substitution of UE DL RSRP for UL propagation is accepted. Each loss sample is corrected TX minus RX in dB. Evaluate the matched phase median difference. The spatial reproducibility predicate also requires repeat independently matched location/beam strata under comparable actual TX, interference and allocated PRBs. These normalized records do not solve propagation or infer beam identity.

For power control, use effective (including applicable ceiling) independently approved power expectations for actual pathloss, allocation and power-control state. Do not use an unconstrained formula whose output exceeds the actual applicable ceiling. Actual power above the effective ceiling beyond tolerance invalidates the comparison. A material residual share is measured across affected occasions. The aligned comparison uses signed residuals of actual minus expected TX and actual minus expected SINR, with independently matched actual/reference interference and per-occasion allocation context. It reports exact Pearson sign and r², and checks material same-direction deviations. With material residuals but no variation, correlation is unknown. This is association, not proof that altering a specific parameter improves performance.

Actual maximum-output-power reduction is measured on the qualified effective ceiling and matched nominal comparator. The backoff-specific evidence needs independently applicable configuration/device support and a documented reduction interval; actual reductions should fall within the interval, with other limiting mechanisms independently differentiated. It does not derive MPR/A-MPR from a nominal device class or propose settings. Concurrent transmission uses independently reconciled distinct observed overlap counts; static configuration alone is not overlap evidence. The separate same-effective-leg comparison uses actual overlapping and matched disjoint non-overlapping PUSCH observations, median paired power loss or decline in independently measured useful bits per eligible second. PHR must satisfy the earlier actual/fresh/applicable independent constraint check.

### MCS, useful payload and decoding

The MCS/TBS predicates use actual decoded valid indices (0–31 is only a normalized input bound, not a claim that all indices are valid in every table). Matching actual table identity and applicable approved envelope is mandatory. Each eligible occasion pairs actual index and TBS divided by actual allocated PRB-symbol count with an independently justified index bound and TBS/resource bound. Both must violate the envelope by specified margins. No MCS table, TBS prediction, or link-adaptation recommendation is embedded. The high format comparison independently qualifies actual high-format and comparable alternative-format first transmissions, reconciling pass, fail and separately resolved DTX outcomes, excluding DTX from actual decoding-failure denominator. Unresolved outcomes or inadequate qualified samples remain unknown.

For useful bytes/resource compare the identical qualified layer, overhead, payload and allocation definition with baseline. Independently reconcile new, actual retransmission, configured repetition and other resource allocations; retransmission and repetition share must remain comparable. Stability of actual matched PUSCH median SINR and first-transmission BLER are separate predicates. A high-BLER predicate that is merely refuted does not demonstrate a normal BLER; the normal predicate requires an absolute small measured current BLER, sufficient actual first-transmission sample support and a stable baseline comparison.

### UL opportunities and TDD

Expected and actual usable UL symbols must be measured on an identical reconciled candidate symbol grid, including eligible direction, access and overhead. A reduced nominal configured UL proportion does not establish actual resource scarcity. The matched scarcity comparison independently reconciles active exposure, actual backlog, actual usable symbols, distinct useful bytes and frequency-width/receive-quality comparators. Require simultaneous usable-symbol rate and useful-data rate reduction with approximately stable useful payload per usable symbol. This is a descriptive normalized decomposition, not a prediction of throughput if TDD pattern is changed.

For cross-link, compare independent actual victim-UL and aggressor-DL overlaps on an aligned **time-and-frequency** grid with clock uncertainty bounded and actual coupling plausible. Actual overlap must be established despite uncertainty upstream; the calculator does not infer it from nominal frame patterns. Both source populations must reconcile; the intersection cannot exceed the victim UL denominator. Independently qualified overlap and non-overlap matched interference observations are measured as a calibrated median dB difference. No arithmetic sum or averaging of logarithmic powers is used; no aggressor attribution, pattern change or synchronization adjustment is authorized.

### Stale report

Actual report age alone is not sufficient to establish an invalidated PHR context. Establish that the report used predates a relevant observed allocation/pathloss change by more than the declared time uncertainty, or that applicability is known false. Unknown relevance or missing observations require an unqualified source, not a false change flag. Compare the old report against a fresh actual independently qualified report with comparable PH type, units, serving cell and valid current context. Report order and age must reconcile and the fresh report must satisfy the previously declared age limit. A virtual or incomparable PH report is not a valid disagreement comparison.

## Criteria, sources and limitations

Example thresholds in the [definition](../examples/evidence-calculation-v034/definition.json): 5 dB propagation increase, 3 dB residual/reduction, r² ≥ 0.64, 25% actual concurrent-transmission share, 2 MCS-index steps and 15% TBS/resource envelope deviation, 10% maximum current BLER for normal test, 5 percentage-point BLER stability, 25% symbol-rate deficit, 10% payload/symbol stability, 20% actual cross-link overlap, 2 microsecond example uncertainty bound, 2 ms PH chronology uncertainty and 4 dB PH disagreement. These are invented criteria for test cases, **not standardized operational thresholds, timers or recommendations**. Normalization contracts require independently qualified source context, lineages, completeness, raw identity, measurement comparability, authorization and matching; arithmetic verifies available count/size/range/partition constraints but does not independently prove the external attestations or solve raw telemetry joins.

Public standards background: [ETSI TS 138 213 V19.1.0 (3GPP TS 38.213)](https://www.etsi.org/deliver/etsi_ts/138200_138299/138213/19.01.00_60/ts_138213v190100p.pdf) describes physical-layer control/power procedures, and [ETSI TS 138 214 V17.15.0 (3GPP TS 38.214)](https://www.etsi.org/deliver/etsi_ts/138200_138299/138214/17.15.00_60/ts_138214v171500p.pdf) covers physical-layer data procedures including applicable MCS and TBS. These references are background only; no vendor-specific mappings or standard-table implementation claimed. The existing exact knowledge-unit provenance remains unchanged.

## Synthetic cases and replay

Nine synthetic isolated cases fully support only their named hypothesis. Normal supports no complete hypothesis. Incomplete power, sync, spatial, HARQ and interference observations leave 26 predicates unknown, with no complete hypothesis. Some supported predicates overlap across hypotheses, e.g., power sharing can also support an effective maximum reduction or near-ceiling power predicate without establishing the other full hypotheses. See [expected states](../examples/evidence-calculation-v034/expected-summary.json).

```sh
python scripts/build_ul_calculation_v034.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v034/definition.json \
 --snapshot examples/evidence-calculation-v034/crosslink.json \
 --overlay examples/evidence-calculation-v034/overlay.json \
 --request examples/evidence-calculation-v034/request.json \
 --pack knowledge/packs/nr-ul-throughput \
 --bindings examples/evidence-bindings/nr-ul-throughput-v023-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.9.yaml
```

The report has 79 exact typed predicate traces and rational arithmetic, with collection and execution authorization false. Implementation coverage is not production or diagnostic readiness. Next: pathloss reference, SRS/channel aging, rank, PUSCH repetition, timing alignment and UL BWP/carrier/device capability as new explicitly scoped calculators.
