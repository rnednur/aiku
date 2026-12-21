# Site energy, capacity efficiency and investment intelligence (v0.18)

48 draft LTE/NR cross-domain AIKUs across six groups, 148 normalized evidence/control flags, 11 public mechanism and methodological references. All are hypotheses/measurement investigations for review, not standardized troubleshooting rules, deployed vendor mappings, validated classifiers or executable changes.

| Group | Distinct questions |
|---|---|
| Measurement and accounting (8) | Effective meter boundary, hierarchy/double counting, time alignment, cumulative register discontinuity, power vs energy, shared allocation, unique delivered volume, distinct active population |
| Intensity and drivers (8) | kWh/GB, kWh/active user, fixed baseload, load/energy slope, RF delivery loss, direction mix, prediction residual, peer comparison |
| Facilities (8) | Cooling, conversion loss, storage recharge, power-source transition, thermal constraints, hardware efficiency, always-on resources, unmetered auxiliaries |
| Coverage/capacity (8) | Low utilization vs blocked demand, resource pressure, sector/band distribution, essential coverage, recipient headroom, wrong bottleneck investment, shared failure-domain risk, demand horizon |
| Energy-saving review (8) | Low-demand opportunity, actual vs configured state, restoration delay, observed coverage regression, neighbor rebound, whole-cluster accounting, modeled vs observed savings, service guardrails |
| Investment (8) | Cost boundary, comparable alternatives, priority uncertainty, coverage contribution, resilience, feasibility constraints, double-counted benefits, post-change attribution |

Sources: [ETSI ES 203 228 v1.3.1](https://www.etsi.org/deliver/etsi_es/203200_203299/203228/01.03.01_60/es_203228v010301p.pdf) and [ITU-T L.1331 (01/2022)](https://www.itu.int/itu-t/recommendations/rec.aspx?lang=en&rec=14940) provide mobile network assessment context. [3GPP TS 28.310 v18.6.0](https://www.etsi.org/deliver/etsi_ts/128300_128399/128310/18.06.00_60/ts_128310v180600p.pdf) provides 5G energy-efficiency and saving-management context. See the manifest for other pinned public source references and applicability; historical PM and methodology references provide context, not actual operator semantics. The schema's provenance class does not imply methodological research is a normative standard.

## Example: arithmetic is not the evidence conclusion

Define a closed window, a site/equipment/cluster accounting boundary, and an eligible service boundary. Let E be qualified nonoverlapping metered energy in kWh, D be unique delivered bytes, and U be the privacy-approved window-distinct active-user aggregate for the entire scope. Then:

- kWh per decimal GB = E / (D / 1e9); bit/J = (8 D) / (3.6e6 E).
- kWh per active user = E / U. Distinct active users cannot be added across overlapping sites or subwindows. User-hours are a separate denominator.
- Aggregate physical energy and unique service volume over a common eligible scope before dividing. Do not average unweighted site ratios, attribute a common meter to each carrier, include repeated protocol bytes as payload, or count net energy twice through a storage/meter hierarchy.
- Leave missing, incomplete, suppressed, unmatched or zero-denominator results unknown. Independently validate energy and service scope, actual activity definition, completeness and unit conversion. These engineering ratios are not standards-conformance claims; metric definitions and allocation must be explicitly versioned.

The offline synthetic example checks top-level boundary and interval against each aggregate, requires explicit completeness and relevant qualification, and provides independent numeric ratios without setting evidence flags.

```sh
aiku validate knowledge/packs/site-energy-investment
aiku search knowledge/packs/site-energy-investment --observation knowledge/packs/site-energy-investment/example-observation.yaml
aiku assess knowledge/packs/site-energy-investment --observation knowledge/packs/site-energy-investment/example-observation.yaml --unit site.en.energy-per-gb
aiku energy-accounting --input examples/energy-accounting/qualified-site.json
aiku evidence-plan knowledge/packs/site-energy-investment --observation examples/evidence-bindings/site-energy-energy-per-gb-unresolved.yaml --unit site.en.energy-per-gb --bindings examples/evidence-bindings/site-energy-energy-per-gb-catalog.yaml --capabilities examples/capabilities/telecom-v0.7.yaml
```

An explicit unit is required to plan missing evidence when the observation has no distinguishing flags. The four assertion routes are full metadata coverage, not observed evidence. Generic symptom alone cannot retrieve a unit. All routes carry exact source/capability/catalog pins, scoped dependencies, and independent tri-state outputs.

## Business-aware scenario

For an observed local reduction, evaluate the same nonoverlapping cluster footprint, qualified receiving load, actual coverage and access/retainability/throughput/QoS outcomes, matched demand and environmental context, and comparator uncertainty. Distinguish local energy difference, cluster difference, and causal effect; a reduced service outcome may make the comparison non-equivalent. Treat the result as an investigation, not authorization to put a radio or network function in an energy-saving state.

Investment options require externally approved cost/benefit scope, forecast vintage and uncertainty, feasibility and policy constraints. No monetary costs, subscriber records, vendor configurations, control commands, financial forecasts or investment optimizer are included.

All 48 fixtures are synthetic known-flag examples; they test retrieval, evidence semantics and safety, not diagnostic performance. The 12 unresolved overlays demonstrate independent unknown evidence routes; no real connector, query or source access is implemented.
