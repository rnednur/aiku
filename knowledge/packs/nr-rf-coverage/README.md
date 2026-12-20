# NR RF coverage, interference and beam management public-research pack

62 draft engineering hypotheses, 190 normalized evidence-request flags, 15 public technical references (3GPP specifications, channel-model technical report and ITU-R recommendation). Pack v0.5.0 uses the existing v0.3 public-research contract. All units remain unvalidated and read-only.

The pack separates actual RF impairment from measurement, sample selection, identity, spatial join and model artifacts. Planning mechanisms are authored hypotheses, not standardized RF planning rules. TR 38.901 and ITU-R P.2109 provide modeling context, not a calibrated site prediction. RF front-end specifications describe applicable laboratory requirements, not field diagnosis or regulatory compliance assessments.

Evidence flags are composite, case-scoped assertions for an authorized analyst or future evidence connector. The engine does not derive these assertions from raw RSRP, SINR, H3 bins, PCI, antenna azimuth, spectrum traces or predictions. Case flags are not independent probabilities, and overlapping mechanisms may coexist. No calibrated thresholds, vendor parameter mappings, recommended write values or execution path are supplied.

## Coverage

| Area | Count |
|---|---:|
| Coverage and propagation | 15 |
| Footprint and antenna | 10 |
| Interference and receiver | 12 |
| Identity and dominance | 7 |
| Beam management | 10 |
| Measurement and spatial evidence | 8 |

### Coverage and propagation

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [dead-zone](units/dead-zone.yaml) | Verified service-unavailable coverage zone | 38.215, 37.320, 38.133 |
| [weak-outdoor](units/weak-outdoor.yaml) | Weak outdoor serving coverage | 38.215, 38.901, 37.320 |
| [weak-indoor](units/weak-indoor.yaml) | Building entry loss impairs indoor radio coverage | P.2109, 38.901, 38.215 |
| [deep-indoor](units/deep-indoor.yaml) | Interior penetration and depth limit service | P.2109, 38.901, 38.215 |
| [basement-coverage](units/basement-coverage.yaml) | Underground or basement shielding limits coverage | P.2109, 38.901, 38.215 |
| [vertical-coverage](units/vertical-coverage.yaml) | High-rise coverage varies across elevation | 38.901, 38.215, 37.320 |
| [indoor-system-gap](units/indoor-system-gap.yaml) | Expected indoor coverage source is unavailable or insufficient | 38.300, 38.215, 37.320 |
| [terrain-shadow](units/terrain-shadow.yaml) | Terrain obstruction creates a spatially coherent deficit | 38.901, 38.215, 37.320 |
| [clutter-shadow](units/clutter-shadow.yaml) | Local structures or vegetation obstruct the serving path | 38.901, 38.215, 37.320 |
| [coverage-gap](units/coverage-gap.yaml) | Insufficient inter-site or inter-sector usable coverage | 38.901, 38.215, 37.320 |
| [low-band-only](units/low-band-only.yaml) | Higher-band coverage absent where low band remains usable | 38.901, 38.306, 38.331 |
| [high-band-eligibility](units/high-band-eligibility.yaml) | Apparent missing band stems from measurement or capability eligibility | 38.306, 38.331, 38.133 |
| [uplink-coverage](units/uplink-coverage.yaml) | Uplink coverage limited despite usable downlink | 38.213, 38.321, 38.215 |
| [redundancy-gap](units/redundancy-gap.yaml) | Coverage depends on a single eligible source | 38.215, 38.300, 37.320 |
| [corridor-gap](units/corridor-gap.yaml) | Route-aligned coverage discontinuity | 38.215, 37.320, 38.901 |

### Footprint and antenna

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [overshoot](units/overshoot.yaml) | Unexpected far-field serving footprint consistent with overshoot | 38.901, 38.215, 37.320 |
| [undershoot](units/undershoot.yaml) | Serving footprint terminates earlier than intended | 38.901, 38.215, 37.320 |
| [azimuth-mismatch](units/azimuth-mismatch.yaml) | Antenna horizontal orientation differs from intended footprint | 38.901, 37.320, 38.215 |
| [downtilt-mismatch](units/downtilt-mismatch.yaml) | Electrical or mechanical tilt discrepancy alters elevation footprint | 38.901, 38.215, 37.320 |
| [height-mismatch](units/height-mismatch.yaml) | Antenna or terrain elevation metadata invalidates footprint comparison | 38.901, 37.320 |
| [sector-identity-mismatch](units/sector-identity-mismatch.yaml) | Observed sector identity inconsistent with physical panel mapping | 38.211, 38.331, 37.320 |
| [tx-path-loss](units/tx-path-loss.yaml) | Unexpected transmit-path loss reduces radiated coverage | 38.104, 38.215, 38.901 |
| [branch-imbalance](units/branch-imbalance.yaml) | Applicable RF branch imbalance degrades spatial performance | 38.104, 38.214, 38.215 |
| [reference-power-shift](units/reference-power-shift.yaml) | Reference signal power shift changes observed footprint | 38.331, 38.213, 38.215 |
| [unavailable-layer](units/unavailable-layer.yaml) | Unavailable cell or carrier creates apparent footprint loss | 38.300, 38.321, 38.331, 28.552 |

### Interference and receiver

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [cochannel-interference](units/cochannel-interference.yaml) | Co-channel activity reduces receive quality | 38.215, 38.214, 38.104 |
| [reference-pollution](units/reference-pollution.yaml) | Multiple strong NR reference signals obscure dominance | 38.215, 38.211, 38.331 |
| [adjacent-interference](units/adjacent-interference.yaml) | Adjacent-channel energy impairs receiver performance | 38.104, 38.101-1, 38.215 |
| [ul-interference](units/ul-interference.yaml) | Uplink receiver interference rise degrades PUSCH quality | 38.104, 38.215, 38.214 |
| [crosslink-interference](units/crosslink-interference.yaml) | TDD direction overlap creates DL-to-UL cross-link candidate | 38.213, 38.331, 38.300 |
| [synchronization-mismatch](units/synchronization-mismatch.yaml) | Time synchronization discrepancy creates unexpected TDD overlap | 38.213, 38.104, 38.331 |
| [external-interference](units/external-interference.yaml) | Non-attributed or external RF energy impairs wanted resources | 38.104, 38.101-1, 38.215 |
| [receiver-blocking](units/receiver-blocking.yaml) | Strong off-channel energy coincides with receiver desensitization | 38.104, 38.101-1 |
| [intermodulation](units/intermodulation.yaml) | Intermodulation product candidate coincides with wanted-band interference | 38.104, 38.101-1 |
| [noise-floor-shift](units/noise-floor-shift.yaml) | Receiver noise baseline shift creates broad degradation | 38.104, 38.215 |
| [receiver-branch](units/receiver-branch.yaml) | Receive-path-specific abnormality reduces coverage | 38.104, 38.214 |
| [intermittent-interference](units/intermittent-interference.yaml) | Transient interference produces recurring quality dips | 38.215, 38.104, 37.320 |

### Identity and dominance

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [pci-collision](units/pci-collision.yaml) | Same-frequency PCI collision within observable overlapping cells | 38.211, 38.331, 38.300 |
| [pci-confusion](units/pci-confusion.yaml) | Neighbor ambiguity from reused PCI in candidate set | 38.211, 38.331, 38.300 |
| [pci-alias](units/pci-alias.yaml) | PCI-only data join aliases distinct physical cells | 38.211, 37.320, 38.331 |
| [dominance-tie](units/dominance-tie.yaml) | Near-equivalent eligible cells create uncertain dominance | 38.215, 38.331, 37.320 |
| [excess-overlap](units/excess-overlap.yaml) | Excessive usable co-channel overlap accompanies quality loss | 38.215, 38.901, 37.320 |
| [insufficient-overlap](units/insufficient-overlap.yaml) | Insufficient usable overlap leaves transition region vulnerable | 38.215, 38.331, 37.320 |
| [better-neighbor](units/better-neighbor.yaml) | Serving choice differs from independently viable RF alternative | 38.331, 38.215, 38.300 |

### Beam management

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [data-beam-mismatch](units/data-beam-mismatch.yaml) | SSB coverage does not represent scheduled data-beam quality | 38.215, 38.214, 38.331 |
| [beam-coverage-hole](units/beam-coverage-hole.yaml) | Configured beam footprint leaves spatially coherent weak region | 38.901, 38.215, 38.331 |
| [beam-selection](units/beam-selection.yaml) | Serving beam is less suitable than a verified available candidate | 38.214, 38.331, 38.215 |
| [beam-switch-instability](units/beam-switch-instability.yaml) | Repeated beam transitions associate with service interruption | 38.331, 38.214, 38.321 |
| [sudden-blockage](units/sudden-blockage.yaml) | Abrupt path blockage degrades directional link | 38.901, 38.215, 38.133 |
| [beam-failure](units/beam-failure.yaml) | Verified beam failure detection associates with service loss | 38.133, 38.321, 38.331 |
| [recovery-no-candidate](units/recovery-no-candidate.yaml) | Beam recovery lacks a usable applicable candidate | 38.133, 38.321, 38.331 |
| [recovery-attempt-failure](units/recovery-attempt-failure.yaml) | Usable candidate exists but beam recovery procedure does not complete | 38.321, 38.331, 38.133 |
| [csi-aging](units/csi-aging.yaml) | Channel-state evidence loses representativeness before use | 38.214, 38.331, 38.215 |
| [srs-beam-quality](units/srs-beam-quality.yaml) | Unrepresentative uplink sounding limits spatial reception context | 38.214, 38.331, 38.215 |

### Measurement and spatial evidence

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [measurement-scope](units/measurement-scope.yaml) | Mismatched RF measurement semantics produce false comparison | 38.215, 38.331, 37.320 |
| [sampling-gap](units/sampling-gap.yaml) | Unobserved or sparsely sampled area mistaken for weak coverage | 37.320, 38.215 |
| [cohort-selection](units/cohort-selection.yaml) | Sampling/device mix shifts apparent radio footprint | 37.320, 38.306, 38.215 |
| [location-error](units/location-error.yaml) | Location uncertainty misplaces apparent RF anomaly | 37.320, 38.215 |
| [spatial-deterioration](units/spatial-deterioration.yaml) | Time-aligned RF footprint deterioration is real within matched cohorts | 38.215, 37.320, 28.552 |
| [prediction-power-residual](units/prediction-power-residual.yaml) | Measured reference-power footprint diverges from calibrated prediction | 38.901, 38.215, 37.320 |
| [prediction-quality-residual](units/prediction-quality-residual.yaml) | Measured quality diverges from modeled interference/quality expectation | 38.901, 38.215, 38.214 |
| [model-miscalibration](units/model-miscalibration.yaml) | Model assumptions diverge from valid measured propagation context | 38.901, P.2109, 37.320 |

## Diagnostic sequence

1. Establish the observation type, eligible cells/carriers, measurement context, uncertainty and sampling. A blank map bin is unknown.
2. Verify cell identity with carrier and resolved full cell identity; distinguish serving choice from maximum measured signal.
3. Compare power, quality, actual link direction, geometry, and plausible overlapping resources; separate interference, propagation, antenna/asset and beam hypotheses.
4. For prediction discrepancies, compare comparable quantities, model inputs and dates; separate model recalibration from actual degradation.
5. Request the discriminating evidence before attributing cause. No live RF tests or configuration changes are authorized by this pack.

The synthetic example and six additional fixtures test conformance, not field accuracy. References and applicability must be evaluated for the actual deployment and release. See the [public research profile](../../../docs/public-research-packs.md).
