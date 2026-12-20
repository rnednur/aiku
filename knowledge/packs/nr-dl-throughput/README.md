# NR DL throughput public-research knowledge pack

34 draft engineering hypotheses, 78 normalized evidence requests, 12 public standards editions. All cases are unvalidated and read-only. See the [profile specification](../../../docs/public-research-packs.md).

## Coverage

| Area | Count |
|---|---:|
| Radio and link quality | 9 |
| Resource scheduling | 4 |
| Configuration and capability | 6 |
| Mobility | 3 |
| RLC and PDCP | 4 |
| Transport and user plane | 3 |
| QoS policy | 2 |
| Measurement and demand | 3 |

### Radio and link quality

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [weak-coverage](units/weak-coverage.yaml) | Weak serving coverage constrains DL data | 38.331, 38.214 |
| [interference](units/interference.yaml) | Co-channel interference reduces link quality | 38.214, 38.331 |
| [beam-quality](units/beam-quality.yaml) | Data beam or beam recovery associated with degradation | 38.214, 38.331 |
| [conservative-mcs](units/conservative-mcs.yaml) | MCS selection unusually conservative | 38.214 |
| [aggressive-mcs](units/aggressive-mcs.yaml) | High selected coding/modulation increases failed DL transmissions | 38.214, 38.321 |
| [low-rank](units/low-rank.yaml) | Reduced scheduled spatial layers constrain goodput | 38.214, 38.306 |
| [stale-csi](units/stale-csi.yaml) | Delayed CSI loses representativeness for scheduling | 38.214, 38.331 |
| [tdd-crosslink](units/tdd-crosslink.yaml) | TDD direction-pattern mismatch is a cross-link interference candidate | 38.213, 38.331 |
| [harq-feedback](units/harq-feedback.yaml) | Missing DL HARQ feedback drives repeated delivery attempts | 38.213, 38.321 |

### Resource scheduling

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [prb-congestion](units/prb-congestion.yaml) | DL resource saturation under sustained demand | 28.552, 38.214 |
| [pdcch-pressure](units/pdcch-pressure.yaml) | Control-channel scheduling pressure limits DL grants | 38.213, 38.214 |
| [scheduler-share](units/scheduler-share.yaml) | Unequal allocation to a backlogged cohort | 38.214, 28.552, 23.501 |
| [dl-slot-scarcity](units/dl-slot-scarcity.yaml) | Reduced DL symbol opportunities limit capacity | 38.213, 38.331 |

### Configuration and capability

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [narrow-bwp](units/narrow-bwp.yaml) | Active DL BWP is narrower than expected | 38.331, 38.300 |
| [scell-inactive](units/scell-inactive.yaml) | Configured secondary cell is inactive during demand | 38.300, 38.321 |
| [ca-unsupported](units/ca-unsupported.yaml) | Desired carrier aggregation combination unsupported | 38.306, 38.300 |
| [device-capability](units/device-capability.yaml) | Negotiated UE capability limits comparison rate | 38.306 |
| [drx-latency](units/drx-latency.yaml) | DRX monitoring periods delay burst delivery | 38.321, 38.331 |
| [measurement-gap](units/measurement-gap.yaml) | Measurement gaps interrupt serving scheduling opportunities | 38.133, 38.331 |

### Mobility

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [handover-interruption](units/handover-interruption.yaml) | Handover-associated interruption reduces effective goodput | 38.300, 38.331 |
| [pingpong](units/pingpong.yaml) | Repeated serving-cell returns consume delivery opportunities | 38.300, 38.331 |
| [secondary-leg-loss](units/secondary-leg-loss.yaml) | Secondary connectivity leg loss removes data path | 38.300, 38.331 |

### RLC and PDCP

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [rlc-retransmission](units/rlc-retransmission.yaml) | RLC AM retransmissions consume delivery capacity | 38.322 |
| [rlc-reassembly](units/rlc-reassembly.yaml) | RLC sequence gaps delay in-order delivery or trigger reassembly processing | 38.322 |
| [pdcp-reordering](units/pdcp-reordering.yaml) | PDCP arrival imbalance increases reordering delay | 38.323, 38.300 |
| [pdcp-discard](units/pdcp-discard.yaml) | PDCP queue aging and configured discard behavior reduce delivered volume | 38.323 |

### Transport and user plane

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [transport-loss](units/transport-loss.yaml) | NR user-plane packet loss limits data delivery | 38.425, 28.552 |
| [transport-flow-control](units/transport-flow-control.yaml) | Backlogged upstream data fails to feed lower-layer scheduler | 38.425 |
| [upstream-bottleneck](units/upstream-bottleneck.yaml) | Upstream path constrains RAN ingress despite radio headroom | 38.300, 28.552 |

### QoS policy

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [qos-ambr](units/qos-ambr.yaml) | Aggregate maximum bit-rate policy constrains non-GBR traffic | 23.501 |
| [qos-mfbr](units/qos-mfbr.yaml) | GBR flow maximum bit-rate policy constrains throughput | 23.501 |

### Measurement and demand

| AIKU | Title | Public mechanism reference(s) |
|---|---|---|
| [application-limited](units/application-limited.yaml) | Low application offered load masquerades as radio degradation | 28.552, 38.300 |
| [measurement-artifact](units/measurement-artifact.yaml) | Counter or denominator change causes apparent degradation | 28.552 |
| [cohort-mix](units/cohort-mix.yaml) | Changing user/service composition depresses aggregate KPI | 28.552, 38.306 |

## Public references

The references substantiate protocol mechanisms; they do not validate any diagnostic rule or suggested intervention.

- [3GPP TS 38.214 — NR physical layer procedures for data (v16.15.0)](https://www.etsi.org/deliver/etsi_ts/138200_138299/138214/16.15.00_60/ts_138214v161500p.pdf): DL data scheduling, transport block determination, CSI reporting and PDSCH procedures (clause 5).
- [3GPP TS 38.213 — NR physical layer procedures for control (v17.7.0)](https://www.etsi.org/deliver/etsi_ts/138200_138299/138213/17.07.00_60/ts_138213v170700p.pdf): PDCCH monitoring and slot format configuration; see clauses 10 and 11.
- [3GPP TS 38.300 — NR and NG-RAN overall description (v18.5.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138300/18.05.00_60/ts_138300v180500p.pdf): Overall radio architecture, mobility, serving cells, bandwidth adaptation and carrier aggregation; see clause 7.7 for CA.
- [3GPP TS 38.331 — NR RRC protocol specification (v18.1.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138331/18.01.00_60/ts_138331v180100p.pdf): RRC configuration of radio resources and measurement reports, including BWP and associated dedicated configuration information elements.
- [3GPP TS 38.321 — NR MAC protocol specification (v17.13.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138321/17.13.00_60/ts_138321v171300p.pdf): MAC DL HARQ, DRX and serving cell management procedures.
- [3GPP TS 38.322 — NR RLC protocol specification (v17.4.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138322/17.04.00_60/ts_138322v170400p.pdf): RLC modes, AM retransmissions and reassembly; clauses 5 and 7.3.
- [3GPP TS 38.323 — NR PDCP protocol specification (v17.5.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138323/17.05.00_60/ts_138323v170500p.pdf): PDCP transmit/receive procedures, discard and reordering; clauses 5 and 7.3.
- [3GPP TS 28.552 — 5G performance measurements (v18.11.0)](https://www.etsi.org/deliver/etsi_ts/128500_128599/128552/18.11.00_60/ts_128552v181100p.pdf): Performance measurement definitions for throughput, radio resource use and related network performance observations.
- [3GPP TS 38.306 — NR UE radio access capabilities (v17.10.0)](https://www.etsi.org/deliver/etsi_ts/138300_138399/138306/17.10.00_60/ts_138306v171000p.pdf): Supported maximum data rate, carrier combinations, bandwidth and layers; clause 4.1.
- [3GPP TS 38.133 — NR requirements for support of radio resource management (v15.10.0)](https://www.etsi.org/deliver/etsi_ts/138100_138199/138133/15.10.00_60/ts_138133v151000p.pdf): Measurement gap applicability and timing; clause 9.1.2.
- [3GPP TS 38.425 — NR user plane protocol (v17.3.0)](https://www.etsi.org/deliver/etsi_ts/138400_138499/138425/17.03.00_60/ts_138425v170300p.pdf): Downlink delivery feedback, desired buffer size/data rate and NR-U sequence information; clauses 5.4 and 5.5.
- [3GPP TS 23.501 — 5G system architecture (v16.17.0)](https://www.etsi.org/deliver/etsi_ts/123500_123599/123501/16.17.00_60/ts_123501v161700p.pdf): 5GS QoS and AMBR/MFBR enforcement; clauses 5.7.1.8 and 5.7.2.
