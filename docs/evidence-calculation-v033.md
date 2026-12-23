# v0.33 — Initial deterministic NR uplink evidence

The existing NR UL throughput pack has 48 knowledge units and 203 required logical routes. This release implements 36 exact routes (17.7%) across eight complete units using 23 UL-specific calculator identities and ten normalized source families. The existing DL family remains at 140/140 across 34 units, 74 calculator identities. Overall 176/3,671 required predicates (4.8%) have implemented calculations; 42 complete units out of 914. These are implementation-coverage counts, not network coverage or diagnostic accuracy.

The UL definition is version 0.6.0 with a separate calculator namespace `synthetic.calculator.ul.`, UL-only scope enforcement and an independent schema/criteria set. Historical DL definitions and all exact knowledge/binding revisions are unchanged. The common engine now takes an explicit family direction and calculator prefix; default DL validation is retained. The exact catalog and route pins remain those of the existing UL binding at capability catalog v0.9. No UL inputs are described as vendor-native counter names.

## Implemented units and arithmetic

| Existing unit | Exact calculations beyond common matched UL useful payload rate |
|---|---|
| `nr.ul.power-limited` | Near-ceiling PUSCH actual TX margin, paired constrained-power allocation/power density tradeoff, fresh actual applicable PHR plus independent power evidence, sustained demand |
| `nr.ul.ul-prb-congestion` | Actual UL resource saturation, simultaneous multi-UE backlog on occupied resources, sustained demand |
| `nr.ul.grant-underallocation` | Matched new-payload grant capacity per backlogged UE-second, paired queue growth in actual headroom opportunities, actual UE backlog, UL PRB headroom |
| `nr.ul.interference` | Calibrated interference increase, stable matched desired signal with independently increasing interference, gNB PUSCH SINR reduction, sustained demand |
| `nr.ul.harq-retransmission` | HARQ retransmission resource share increase, aligned useful new payload per total resource reduction, actual first-transmission BLER increase, sustained demand |
| `nr.ul.sr-delay` | SR pending delay increase, paired queue-to-first-useful-grant latency/SR delay alignment, actual UE backlog |
| `nr.ul.bsr-stale` | BSR age or known inapplicable LCG, persistent actual independent queue discrepancy beyond decoded quantization and time uncertainty, actual UE backlog |
| `nr.ul.missed-ul-grant` | Verified DCI reception failures and associated no-PUSCH outcomes, actual UE backlog |

For every hypothesis, useful UL throughput is calculated as 8 × sum(distinct delivered payload bytes) / sum(eligible active seconds), comparing identical payload/time semantics in disjoint matched reference/current windows. This is not the arithmetic mean of UE rates or offered PHY TBS. Independently observed backlogged bearer time establishes ordinary sustained demand; the actual UE backlog predicate additionally requires authorized independent queue observation in eligible new-data scheduling opportunities. A BSR alone is not that observation.

### PUSCH power and PHR

The applicable maximum is per actual PUSCH occasion rather than device nominal class. For each paired actual or authorized reconstructed TX and effective ceiling, margin = effective maximum minus measured total TX, in dB. A negative gap beyond declared measurement tolerance invalidates the comparison. Evaluate fraction of distinct affected opportunities near ceiling; aggregate by sustained-bin criterion. PHR requires actual decoded applicable (not virtual), time-aligned report/type and carrier/cell, with no known invalidating change and independently measured effective TX/ceiling. Low PH and near-ceiling evidence must agree; a stale or incompatible PHR is unknown. PH is not equated numerically to the independent actual TX residual.

The allocation comparison requires independently matched pairs of distinct actual smaller and larger PRB allocations with same numerology/duration, propagation/interference/UE context, and calibrated received desired power per PRB. Require larger allocation and stable constrained total transmit power at its effective maximum. Compare paired median received density loss or independently observed useful-rate loss. No total dBm observations are summed, no allocation-size-derived power estimate substitutes for measured TX, and no predicted spectral-efficiency/TBS model is implied. Equal vector length is a consistency check, not proof of identity or matching.

### Usable grants and demand

Resource utilization = allocated / actual eligible PRB-symbols, not total configured spectrum. Configuration and scheduler must use the same stable denominator excluding unavailable direction, symbols and overhead. The multi-UE predicate requires independently measured **simultaneous** multi-UE (at least two distinct eligible backlogged UEs) and occupied resource cell-time. The actual occupied time and eligible time are independently checked; separate nonconcurrent demand and utilization aggregates do not establish the intersection.

New-payload grant capacity excludes retransmissions, configured repetitions and overhead, and is normalized per independently reconciled backlogged UE-time in each phase. Compare current and matched reference rates. Queue growth is measured on a conserved UE population across paired headroom episodes; start/end bytes and independent opportunity count refer to identical qualified episodes, not unrelated cell-wide queue and resource data. A lack of offered traffic is not evidence of a scheduling problem.

### Receiver conditions

Compare calibrated median receiver interference (or noise plus interference) across like measurement method, reference bandwidth, resource timing and matched scope. SINR refers to actual received gNB PUSCH quality, never downlink RSRP. The desired-signal predicate additionally matches actual TX power and allocation in paired current/reference bins, and requires increased interference and stable desired receive power in those same bins. Incompatible transmit-power or resource context is unknown, not a refutation of interference. These are descriptive support tests, not aggressor identification.

### HARQ

First-transmission population = confirmed CRC-pass + confirmed CRC-fail + separately resolved DTX, with no unresolved outcomes; denominator for decoding BLER = CRC-pass + CRC-fail. DTX is explicitly reported separately and does not enter that denominator. The distinct allocated PUSCH-resource partition is new attempt + actual HARQ retransmission + configured repetitions + other resolved allocation; unknown or overlapping accounting cannot establish retransmission share. Compare resource-weighted retransmission share with approved baseline. A separate qualified aligned joint observation compares useful delivered bytes per total allocation during elevated retransmission share. It does not infer loss from repeats or count repetitive transmissions as new useful bytes.

### SR, BSR and missed grants

SR delay uses independently reconciled distinct SR-applicable new-backlog episodes with complete eligible follow-up. The latency comparison pairs SR pending duration with queue-to-first-useful-grant delay on the same episodes; pending time must be contained within the queue delay. Require median delay increases and a stable non-SR residual across matched bins. This descriptive decomposition is not a causal estimate of delay that would vanish if SR changed. Censored or pending-only episodes are unqualified unless follow-up is resolved upstream.

BSR is normalized to decoded finite LCG-specific byte bounds, with independent queue bytes at the decision time and a qualified conservative timing uncertainty allowance. Residual outside the range is max(0, lower−queue−allowance, queue−upper−allowance). Require sustained material mismatch. A known wrong LCG can support the stale/inapplicable predicate, but cannot support a numeric queue mismatch under that LCG. Missing data, open-ended report bounds and unresolved applicable format are unknown. The example report age and byte thresholds are illustrative, not protocol timers or quantization-table values.

For missed grants, pair the actual relevant issued dynamic grant population with independently verified UE DCI results, separate successful reception from verified nonreception, and require complete outcome accounting. Match actual no-TX/TX outcomes on failed occasions; unresolved or absent trace is not a verified no-transmission. Both fractions use all qualified issued grants as denominator, so known complete zero failures can be refutation without a zero-denominator error.

## Versioned illustrative rules and source contracts

The [definition](../examples/evidence-calculation-v033/definition.json) specifies example 20% goodput decline, 1.5 dB near-ceiling margin, 2 dB low PHR, 40 ms example age limits, 90% utilization, 30% resource headroom, 25% grant capacity decline, 3 dB interference/SINR change, 15 percentage-point retransmission share increase, 10 percentage-point actual decoding BLER rise, 10 ms SR delay increase, 200 byte BSR residual outside finite decoded bounds and 10% confirmed failed-grant share. These are invented test criteria, not standardized settings or recommended operating thresholds.

All source records are synthetic prequalified typed observations. Each group has explicit context, per-bin lineage and completeness tokens; exact lineage matching, stable context, source freshness, units, support and accounting constraints are checked. Underlying per-occasion identity, calibrated measurement quality, actual episode pairing, independent attestations and correct normalization are upstream dependencies. The framework does not parse raw DCI, validate physical-layer reconstructions or authorize UE trace collection.

The existing knowledge pack provenance remains authoritative for the logical predicates. Public standards background for power and MAC semantics: [ETSI TS 138 213 V18.6.0 (3GPP TS 38.213)](https://www.etsi.org/deliver/etsi_ts/138200_138299/138213/18.06.00_60/ts_138213v180600p.pdf), [ETSI TS 138 321 V17.7.0 (3GPP TS 38.321)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138321/17.07.00_60/ts_138321v170700p.pdf). No standards formula/table has been copied into the synthetic input or claimed to be implemented; criteria must be calibrated against applicable release, vendor, operator and source definitions.

## Synthetic scenarios and replay

Eight isolated fixtures each fully support only its named hypothesis; normal supports no complete hypothesis; missing power/control/HARQ/interference inputs leave 14 predicates unknown and no complete hypothesis. Several other predicates (symptom, demand, headroom) can overlap; fully supported does not mean uniquely causal. See [expected predicate states](../examples/evidence-calculation-v033/expected-summary.json).

```sh
python scripts/build_ul_calculation_v033.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation-v033/definition.json \
  --snapshot examples/evidence-calculation-v033/power-limited.json \
  --overlay examples/evidence-calculation-v033/overlay.json \
  --request examples/evidence-calculation-v033/request.json \
  --pack knowledge/packs/nr-ul-throughput \
  --bindings examples/evidence-bindings/nr-ul-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
```

The typed replay has 36 exact predicate traces and rational measurements. No collection authorization, live source access, physical counter mapping, query execution, causal adjudication or network-change path is included. v0.34 can expand UL power-control/pathloss, MCS, TDD slot/cross-link and PHR staleness evidence while keeping direction-specific contracts.
