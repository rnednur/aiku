# Public FWA qualification and experience research pack (v0.14.0)

72 draft AIKUs, 220 evidence/control flags, 49 pinned public technical references
and 43 synthetic examples. These are authored engineering hypotheses, not
standardized troubleshooting rules, commercial eligibility decisions or
independently reviewed diagnostic results. LTE/NR selectors are coarse filters:
verify actual fixed installation, access/band/architecture, local network,
service path, effective policy, capability, measurement and release independently.

| Area | Units |
|---|---:|
| Qualification, coverage prediction and building context | 10 |
| Cellular RF, link quality and installation | 12 |
| Capacity, admission, service policy and demand | 10 |
| Gateway, CPE lifecycle and WAN health | 10 |
| In-premises Wi-Fi, Ethernet and traffic boundaries | 10 |
| End-to-end service experience and nonradio attribution | 10 |
| Customer fingerprint, time series and geospatial cohorts | 10 |

## Engineering boundaries

- Separate candidate qualification, actual installation and effective traffic-bearing
  serving association, forecast/model revision, observed performance, and operator
  eligibility criteria. A statistical RF prediction or capacity forecast is not a
  measured service guarantee. No automatic qualification, sales/admission decision,
  propagation engine, demand estimator or threshold is implemented.
- Footprint, location and height uncertainty, terrain, materials, actual indoor/
  outdoor/MDU scenario and environmental context may alter the modeled path.
  Preserve geometry source vintage, horizontal/vertical reference, resolution,
  missing attributes and plausible model cases. Do not infer materials, floor,
  actual CPE position or path visibility from a footprint, age or centroid.
  Building entry loss and indoor/vegetation/rain models are statistical or
  scenario-specific; a propagation model is not measured attenuation.
- LTE/NR RSRP/reference signals, quality, power headroom, actual granted time/
  frequency resources, effective layer count, link recovery, carrier activation
  and unique delivered service are distinct. Compare comparable active exposure;
  nominal maximum throughput or PRB use alone does not establish a limitation.
  FR2 and other feature-specific hypotheses require actual applicability.
- Preserve actual installed gateway state, cellular session/bearer and path roles,
  local Wi-Fi client/AP/mesh and wired boundaries. A Wi-Fi PHY rate or client
  throughput is not a cellular WAN goodput measure. A local backhaul or gateway
  processing issue may coexist with radio, transport or application impairment.
  BBF residential Wi-Fi laboratory test conditions are not production guarantees.
- Distinguish intended profile/rate cap, measured busy-hour resource service,
  offered demand, observed delivery, and prequalification forecast assumptions.
  Geometry and RF alone cannot prove spare capacity or entitlement.
- Use only existing authorized measurement results. Qualify test endpoint roles,
  protocol, duration, direction, traffic and measurement semantics; separate
  RTT, directional delay, delay variation, late delivery, unique loss and unknown.
  No active speed test, probe, scan, device action, query or configuration change.
- For premise/cohort fingerprints, use effective-time pseudonymous relationships,
  comparable active exposure and independently verified service outcomes, not
  alarms or current inventory alone. Preserve missing intervals, device replacement,
  common-support controls and location/measurement selection uncertainty.
  Technical service exposure is not churn, satisfaction or financial risk prediction.
- No addresses, precise customer coordinates, MACs, real identifiers, raw
  diagnostics, credentials, payload, internal policy or actual customer measurements
  are included. No physical CPE installation or hardware action is advised.

## Try it

```sh
aiku validate knowledge/packs/fwa-experience
aiku search knowledge/packs/fwa-experience --observation knowledge/packs/fwa-experience/example-observation.yaml --top-k 5
aiku assess knowledge/packs/fwa-experience --observation knowledge/packs/fwa-experience/example-observation.yaml --unit fwa.exp.home-wifi-bottleneck
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-qualification-calibration-gap-incomplete.yaml --unit fwa.exp.qualification-calibration-gap --bindings examples/evidence-bindings/fwa-qualification-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-home-wifi-bottleneck-incomplete.yaml --unit fwa.exp.home-wifi-bottleneck --bindings examples/evidence-bindings/fwa-home-wifi-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
aiku evidence-plan knowledge/packs/fwa-experience --observation examples/evidence-bindings/fwa-busy-hour-capacity-incomplete.yaml --unit fwa.exp.busy-hour-capacity --bindings examples/evidence-bindings/fwa-busy-hour-catalog.yaml --capabilities examples/capabilities/telecom-v0.4.yaml
```

Three pinned Markdown recipes:
[qualification calibration](../../../examples/recipes/fwa-qualification-calibration.md),
[home Wi-Fi versus WAN](../../../examples/recipes/fwa-home-wifi-boundary.md),
[busy-hour capacity](../../../examples/recipes/fwa-busy-hour-capacity.md).
See [synthetic premise fingerprint walkthrough](../../../examples/fwa/fingerprint-walkthrough.md).
The planner requests symbolic missing-evidence contracts; it does not implement
raw-record joins, predicates on actual measurements, qualification decisions or
field validation.
