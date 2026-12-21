# NR HARQ, BLER and radio reliability research pack (v0.9.0)

56 draft hypotheses across six mechanism groups, 172 composite evidence/control flags and 15 public mechanism references. Every unit is an authored engineering hypothesis, not a standardized troubleshooting rule or validated vendor recommendation. No network changes, secrets, proprietary counters, or subscriber data are included.

## Investigation model

- Track an actual transport block by direction, cell, process, codeword, grant/NDI context and lifecycle. A process number alone is not an identity; configured repetitions are distinct from verified feedback-driven retries. Never infer a universal retry limit.
- Separate initial decode failure, actual feedback outcome, unresolved delivery at known termination and censored history. Define numerator, eligible denominator, direction, measurement interval and missing/ambiguous outcomes before comparing rates. NACK/DTX, CRC failure and residual failure are not interchangeable.
- Discriminate data, scheduling-control and feedback paths; match actual HARQ-ACK codebook, UCI resource, timing and configured grant context. CSI/RSRP alone does not establish data-channel quality. Compare eligible RF, format, rank, size, device and service cohorts.
- Account repeat resource-time and unique payload separately by layer. MAC HARQ and RLC AM retries may overlap; UM is not AM; PDCP reordering/duplication can change delivery outcomes independently.
- RLM indications, beam recovery, RLF and mobility procedure outcomes are not synonyms for data BLER. Associate events by verified context and timing; association is not causality.
- Composite flags require independently corroborated evidence, valid measurement definitions and approved read-only scope. The engine does not parse traces, compute rates, infer a scheduler algorithm, derive the flags, or optimize parameters. No default target BLER, timer or retransmission settings are prescribed. Public source editions describe mechanisms, not a claim of exact release or feature applicability.

## Unit inventory


### Downlink decoding and HARQ feedback (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [dl-initial-failure](units/dl-initial-failure.yaml) | DL first-transmission transport block decoding failures rise | 38.212, 38.214, 38.321, 38.213 |
| [dl-residual-failure](units/dl-residual-failure.yaml) | DL transport block remains undecoded after observed HARQ delivery attempts | 38.321, 38.212, 38.214, 38.322 |
| [dl-feedback-loss](units/dl-feedback-loss.yaml) | UE decodes DL data but expected HARQ feedback is not reliably received | 38.213, 38.321, 38.214 |
| [dl-feedback-map](units/dl-feedback-map.yaml) | HARQ-ACK codebook association ambiguity mimics incorrect DL outcome | 38.213, 38.212, 38.331 |
| [dl-dci-miss](units/dl-dci-miss.yaml) | Missed DL scheduling control is mistaken for PDSCH decoding failure | 38.213, 38.212, 38.321, 38.331 |
| [dl-codeword-asymmetry](units/dl-codeword-asymmetry.yaml) | One DL codeword has disproportionate decoding failure | 38.214, 38.212, 38.213 |
| [dl-soft-combining](units/dl-soft-combining.yaml) | Additional DL HARQ attempts deliver less incremental recovery than expected | 38.212, 38.321, 38.214 |
| [dl-process-reuse](units/dl-process-reuse.yaml) | DL HARQ process reuse or reset is misclassified as a retransmission | 38.321, 38.214, 38.331 |
| [dl-repeat-overhead](units/dl-repeat-overhead.yaml) | DL HARQ retransmission resource-time reduces useful new-payload service | 38.214, 38.321, 28.552 |

### Uplink HARQ and receive-path reliability (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [ul-initial-crc](units/ul-initial-crc.yaml) | Scheduled new UL transport block fails gNB decoding | 38.212, 38.214, 38.321 |
| [ul-no-transmission](units/ul-no-transmission.yaml) | Expected PUSCH opportunity lacks confirmed UE transmission | 38.213, 38.214, 38.321, 38.331 |
| [ul-power-clipping](units/ul-power-clipping.yaml) | UL HARQ failures are associated with UE transmit power constraint | 38.213, 38.214, 38.321 |
| [ul-interference](units/ul-interference.yaml) | UL HARQ failures coincide with raised gNB receive interference | 38.211, 38.213, 38.215, 38.214 |
| [ul-rv-recovery](units/ul-rv-recovery.yaml) | UL repeated transmissions provide weak conditional decoding recovery | 38.212, 38.214, 38.321 |
| [ul-process-reuse](units/ul-process-reuse.yaml) | UL process reuse across NDI or configured-grant context distorts repeat counts | 38.321, 38.214, 38.331 |
| [ul-grant-repeat](units/ul-grant-repeat.yaml) | Configured UL repetitions are mistaken for feedback-driven retries | 38.214, 38.321, 38.331 |
| [ul-repeat-overhead](units/ul-repeat-overhead.yaml) | UL HARQ repeat resource use limits new UL service | 38.214, 38.321, 28.552 |
| [ul-residual-failure](units/ul-residual-failure.yaml) | UL transport block remains unresolved through observed HARQ lifetime | 38.321, 38.322, 38.214 |

### RF quality, coding and link adaptation (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [mcs-aggressive](units/mcs-aggressive.yaml) | Selected MCS is associated with elevated first-attempt error rate | 38.214, 38.212, 38.215 |
| [mcs-conservative](units/mcs-conservative.yaml) | Very low initial errors coexist with low payload efficiency and robust transport formats | 38.214, 38.212, 28.552 |
| [cqi-aging](units/cqi-aging.yaml) | DL format selection is associated with stale or mismatched CSI | 38.214, 38.331, 38.215 |
| [rank-codeword-risk](units/rank-codeword-risk.yaml) | High-rank scheduling is associated with lower per-stream decoding reliability | 38.214, 38.211, 38.212 |
| [weak-signal](units/weak-signal.yaml) | HARQ errors concentrate in a weak desired-signal cohort | 38.215, 38.214, 38.211 |
| [interference-burst](units/interference-burst.yaml) | Short receive-quality deterioration aligns with clustered HARQ failures | 38.211, 38.215, 38.214, 28.552 |
| [beam-context](units/beam-context.yaml) | Scheduled data errors align with an adverse beam or reference-signal context | 38.211, 38.214, 38.331, 38.215 |
| [tbs-mix](units/tbs-mix.yaml) | Transport-block size changes distort aggregate error comparisons | 38.214, 38.212, 28.552 |
| [rv-context](units/rv-context.yaml) | Redundancy-version history cannot be reconciled with expected transmission context | 38.212, 38.214, 38.321 |

### Timing, UCI and scheduling opportunity (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [feedback-opportunity](units/feedback-opportunity.yaml) | Expected DL HARQ feedback cannot be associated with an eligible uplink occasion | 38.213, 38.331, 38.214 |
| [uci-multiplexing](units/uci-multiplexing.yaml) | HARQ-ACK outcome ambiguity arises during UCI multiplexing or collision | 38.213, 38.212, 38.321 |
| [pucch-quality](units/pucch-quality.yaml) | DL HARQ feedback reception degrades with poor PUCCH receive quality | 38.213, 38.211, 38.212 |
| [harq-rtt-delay](units/harq-rtt-delay.yaml) | Long interval between same-block attempts delays recovery | 38.213, 38.214, 38.321 |
| [harq-process-pressure](units/harq-process-pressure.yaml) | Occupied eligible HARQ processes constrain new-data scheduling | 38.321, 38.214, 38.213 |
| [tdd-opportunity](units/tdd-opportunity.yaml) | Direction-specific TDD opportunities prolong HARQ recovery intervals | 38.213, 38.214, 38.331 |
| [drx-context](units/drx-context.yaml) | DRX or state-transition context confounds interpretation of delayed HARQ activity | 38.321, 38.331, 38.213 |
| [bwp-context](units/bwp-context.yaml) | Changes in active BWP context confound HARQ event matching | 38.321, 38.331, 38.213, 38.214 |
| [recovery-priority](units/recovery-priority.yaml) | Timing of retransmission service differs across eligible scheduled demand cohorts | 38.321, 38.214, 28.552 |

### RLC, PDCP and end-to-end residuals (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [rlc-am-recovery](units/rlc-am-recovery.yaml) | RLC AM recovery follows unresolved MAC delivery | 38.322, 38.321, 38.323 |
| [rlc-status-delay](units/rlc-status-delay.yaml) | RLC AM status feedback or poll-response timing prolongs recovery | 38.322, 38.321, 38.331 |
| [rlc-segment-gap](units/rlc-segment-gap.yaml) | Missing RLC segment prevents complete SDU delivery | 38.322, 38.321 |
| [rlc-reassembly-gap](units/rlc-reassembly-gap.yaml) | Reassembly waiting or timer outcome contributes to higher-layer delivery delay | 38.322, 38.331, 38.323 |
| [rlc-max-retx](units/rlc-max-retx.yaml) | Applicable RLC AM maximum retransmission indication is associated with radio failure | 38.322, 38.331, 38.321 |
| [rlc-um-loss](units/rlc-um-loss.yaml) | RLC UM missing data persists without AM retransmission recovery | 38.322, 38.321, 38.323 |
| [rlc-repeat-overhead](units/rlc-repeat-overhead.yaml) | RLC AM retransmitted data amplifies apparent radio traffic | 38.322, 38.321, 28.552 |
| [pdcp-reorder](units/pdcp-reorder.yaml) | PDCP reordering delays delivery despite some successful radio blocks | 38.323, 38.322, 38.331 |
| [pdcp-duplication](units/pdcp-duplication.yaml) | PDCP duplicate transmission distorts radio reliability and efficiency comparison | 38.323, 38.331, 38.322 |

### Radio-link events, cohort and measurement quality (11)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [rlf-t310](units/rlf-t310.yaml) | Applicable T310 expiry corroborates a radio-link failure path | 38.331, 38.133, 38.321 |
| [rlm-recovered](units/rlm-recovered.yaml) | Transient radio-link indication episode resolves without confirmed RLF | 38.331, 38.133, 38.300 |
| [beam-failure-recovery](units/beam-failure-recovery.yaml) | Beam failure/recovery episode aligns with temporary HARQ impairment | 38.321, 38.331, 38.213, 38.133 |
| [mobility-harq](units/mobility-harq.yaml) | HARQ impairment precedes or follows a verified mobility event | 38.331, 38.321, 38.300, 28.552 |
| [device-cohort](units/device-cohort.yaml) | Device cohort shows disproportionate HARQ failure under matched conditions | 38.306, 38.214, 28.552 |
| [chronic-cluster](units/chronic-cluster.yaml) | Spatial or temporal HARQ failure cluster persists across matched exposures | 28.552, 37.320, 38.215 |
| [qos-mix](units/qos-mix.yaml) | HARQ outcome differences across QoS cohorts reflect distinct service or transmission context | 23.501, 38.321, 38.331, 28.552 |
| [mix-normalization](units/mix-normalization.yaml) | Aggregate HARQ shift is explained by changing exposure composition | 28.552, 38.214, 38.321 |
| [initial-rate-denominator](units/initial-rate-denominator.yaml) | HARQ initial failure metric is distorted by incompatible outcome denominator | 28.552, 38.321, 38.213, 38.214 |
| [trace-process-alignment](units/trace-process-alignment.yaml) | Incomplete or misaligned cross-layer traces create apparent HARQ or RLC anomalies | 28.552, 38.321, 38.322, 37.320 |
| [predicted-rf-residual](units/predicted-rf-residual.yaml) | Observed HARQ outcomes differ from a calibrated RF-based reliability prediction | 38.214, 38.215, 37.320, 28.552 |

## Try the synthetic fixtures

```sh
aiku validate knowledge/packs/nr-harq-reliability
aiku search knowledge/packs/nr-harq-reliability --observation knowledge/packs/nr-harq-reliability/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-harq-reliability --observation knowledge/packs/nr-harq-reliability/example-observation.yaml --unit nr.harq.dl-initial-failure
```

The example and sixteen additional synthetic fixtures exercise conformance, not diagnostic accuracy. See [public research profile](../../../docs/public-research-packs.md).
