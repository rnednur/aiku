# NR UL throughput public-research knowledge pack

48 draft hypotheses, 108 normalized evidence flags, 12 public standards editions. All cases are unvalidated, read-only and not vendor-certified. Uses the existing v0.3 public-research contract; pack version 0.4.0.

The knowledge is explicitly uplink-directional: gNB PUSCH observations rather than DL CQI/RSRP proxies; actual UE power limits and PHR context; actual UL grants, buffer status, PUSCH HARQ and data-path boundaries. Applicability statements are prose and must be checked independently. Standards support mechanisms, not the authored diagnostic inference. No proprietary counter names, change values, field-validation claims or network execution.

## Coverage

| Area | Count |
|---|---:|
| Power and coverage | 7 |
| Interference and reception | 5 |
| Scheduling and control | 10 |
| PHY and HARQ | 7 |
| Configuration and capability | 5 |
| Mobility and access | 3 |
| Protocol and service path | 8 |
| Measurement and demand | 3 |

### Power and coverage

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [power-limited](units/power-limited.yaml) | UE transmit-power ceiling constrains useful PUSCH rate | 38.213, 38.321, 38.214 |
| [high-pathloss](units/high-pathloss.yaml) | High uplink path loss constrains received signal | 38.213, 38.331, 38.214 |
| [power-control-bias](units/power-control-bias.yaml) | PUSCH power-control operating point mismatches link conditions | 38.213, 38.331 |
| [pathloss-reference](units/pathloss-reference.yaml) | Pathloss-reference mismatch distorts uplink power estimate | 38.213, 38.331 |
| [power-backoff](units/power-backoff.yaml) | Applicable UE power reduction constrains uplink output | 38.101-1, 38.213, 38.306 |
| [power-sharing](units/power-sharing.yaml) | Simultaneous uplink transmissions compete for UE power | 38.213, 38.306, 38.300 |
| [power-headroom-stale](units/power-headroom-stale.yaml) | Stale power-headroom evidence misrepresents current limit | 38.321, 38.213 |

### Interference and reception

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [interference](units/interference.yaml) | In-band uplink interference degrades PUSCH reception | 38.214, 38.213, 28.552 |
| [crosslink](units/crosslink.yaml) | TDD DL-to-UL cross-link interference candidate | 38.213, 38.331, 38.300 |
| [receiver-branch](units/receiver-branch.yaml) | Receive branch asymmetry reduces uplink combining benefit | 38.214, 38.300 |
| [srs-quality](units/srs-quality.yaml) | Unrepresentative uplink sounding constrains scheduling decisions | 38.214, 38.331 |
| [channel-aging](units/channel-aging.yaml) | Rapid channel variation makes uplink estimates stale | 38.214, 38.331 |

### Scheduling and control

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [ul-prb-congestion](units/ul-prb-congestion.yaml) | Uplink resource saturation under active demand | 28.552, 38.214, 38.321 |
| [ul-slot-scarcity](units/ul-slot-scarcity.yaml) | Limited usable UL symbol opportunities constrain rate | 38.213, 38.331, 38.214 |
| [grant-underallocation](units/grant-underallocation.yaml) | Backlogged UE receives insufficient useful UL grants | 38.214, 38.321, 28.552 |
| [pdcch-pressure](units/pdcch-pressure.yaml) | Control-channel pressure limits dynamic uplink grants | 38.213, 38.214, 38.321 |
| [missed-ul-grant](units/missed-ul-grant.yaml) | UE misses intended dynamic uplink scheduling grant | 38.213, 38.214, 38.321 |
| [sr-delay](units/sr-delay.yaml) | Scheduling-request delay postpones uplink service | 38.321, 38.331, 38.213 |
| [bsr-stale](units/bsr-stale.yaml) | Buffer-status view lags actual uplink backlog | 38.321, 38.331 |
| [logical-channel-priority](units/logical-channel-priority.yaml) | Logical-channel prioritization redistributes granted uplink capacity | 38.321, 38.331, 23.501 |
| [configured-grant-gap](units/configured-grant-gap.yaml) | Configured grant opportunities do not match uplink demand | 38.214, 38.321, 38.331 |
| [drx-monitoring](units/drx-monitoring.yaml) | Control monitoring behavior delays uplink burst grants | 38.321, 38.213, 38.331 |

### PHY and HARQ

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [conservative-mcs](units/conservative-mcs.yaml) | Conservative UL MCS limits new payload per resource | 38.214, 38.306 |
| [aggressive-mcs](units/aggressive-mcs.yaml) | Aggressive UL MCS contributes to unsuccessful decoding | 38.214, 38.321 |
| [ul-rank-low](units/ul-rank-low.yaml) | Reduced scheduled UL spatial layers constrain rate | 38.214, 38.306, 38.331 |
| [harq-retransmission](units/harq-retransmission.yaml) | UL HARQ retransmission overhead consumes PUSCH opportunities | 38.321, 38.214 |
| [harq-process-stall](units/harq-process-stall.yaml) | Outstanding UL HARQ processes limit new transmissions | 38.321, 38.214 |
| [pusch-repetition](units/pusch-repetition.yaml) | Configured PUSCH repetition trades capacity for reliability | 38.214, 38.331 |
| [timing-alignment](units/timing-alignment.yaml) | Uplink timing misalignment coincides with reception loss | 38.213, 38.321, 38.331 |

### Configuration and capability

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [narrow-ul-bwp](units/narrow-ul-bwp.yaml) | Active UL BWP restricts usable bandwidth | 38.331, 38.300, 38.214 |
| [ul-ca-inactive](units/ul-ca-inactive.yaml) | Expected UL carrier contribution is unavailable | 38.300, 38.321, 38.306 |
| [ul-ca-unsupported](units/ul-ca-unsupported.yaml) | UE uplink carrier combination is unsupported | 38.306, 38.300 |
| [device-capability](units/device-capability.yaml) | UE UL capability constrains achievable comparison rate | 38.306, 38.214 |
| [supplementary-uplink](units/supplementary-uplink.yaml) | Expected supplementary uplink path does not contribute | 38.300, 38.331, 38.306 |

### Mobility and access

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [mobility-interruption](units/mobility-interruption.yaml) | Mobility-related uplink interruption reduces goodput | 38.300, 38.331, 38.321 |
| [measurement-gap](units/measurement-gap.yaml) | Applicable measurement gaps interrupt uplink opportunities | 38.133, 38.331 |
| [secondary-leg-loss](units/secondary-leg-loss.yaml) | Secondary connectivity leg loss removes uplink data path | 38.300, 38.331, 38.323 |

### Protocol and service path

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [rlc-retransmission](units/rlc-retransmission.yaml) | UL RLC AM retransmission load reduces new payload | 38.322, 38.321 |
| [rlc-reassembly](units/rlc-reassembly.yaml) | UL RLC receive reassembly delays upper-layer delivery | 38.322 |
| [pdcp-reordering](units/pdcp-reordering.yaml) | Uplink PDCP arrival imbalance delays delivery | 38.323, 38.300 |
| [pdcp-discard](units/pdcp-discard.yaml) | Uplink sender PDCP discard reduces delivered volume | 38.323 |
| [transport-loss](units/transport-loss.yaml) | Post-radio uplink transport loss reduces end-to-end delivery | 38.300, 28.552 |
| [downstream-bottleneck](units/downstream-bottleneck.yaml) | Post-radio uplink path or destination constrains goodput | 38.300, 28.552 |
| [qos-ambr](units/qos-ambr.yaml) | Directional aggregate rate policy constrains uplink | 23.501, 38.300 |
| [qos-mfbr](units/qos-mfbr.yaml) | Directional GBR flow maximum rate constrains uplink | 23.501, 38.300 |

### Measurement and demand

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [application-limited](units/application-limited.yaml) | Limited UL offered load masquerades as capacity loss | 28.552, 38.300 |
| [measurement-artifact](units/measurement-artifact.yaml) | Uplink KPI semantics change creates apparent rate degradation | 28.552 |
| [cohort-mix](units/cohort-mix.yaml) | UL aggregate shifts with user or traffic composition | 28.552, 38.306 |

## Diagnostic use

1. Establish a consistent UL goodput boundary, denominator and offered demand (a capacity test is not the same as a service-rate counter).
2. Compare UE power, receiving PUSCH quality and actual usable UL resources under matched contexts.
3. Request distinguishing evidence for the competing power, interference, demand, scheduling and protocol hypotheses. Omitted evidence stays unknown.
4. Localize loss after successful radio payload delivery before attributing end-to-end loss to the radio.
5. Keep recommendations read-only; independent expert review and field validation are prerequisites for a production intervention pack.

See [public research profile](../../../docs/public-research-packs.md). All fixture observations are synthetic and demonstrate conformance only.
