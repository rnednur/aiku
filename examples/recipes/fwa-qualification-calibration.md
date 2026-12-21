# Synthetic recipe: compare qualification forecast with installed service

**Recipe:** `synthetic.fwa_qualification_calibration`, version 0.1.0.
**AIKU:** `fwa.exp.qualification-calibration-gap`, revision 0.14.0.
**Binding:** `synthetic.fwa_qualification_calibration.binding`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.4.0.

Illustrative OKF-style metadata only. This is a post-install calibration
investigation requiring an eligible observed outcome, not a pre-sale automated
address qualification engine. No ray tracing, propagation calculation, query,
active test, policy decision, or external access is implemented.

## Scope and acquisition

Use pseudonymized premise/gateway, actual session/serving cell/path, observed
local link, direction and a common declared observation window. Independently
resolve historical effective-time mappings. A separate candidate-cell token is
mandatory: the predicted cell/band is not necessarily the actual serving cell.
Match candidate model/version, forecast scenario and installation conditions to
the actual observed period. Never retrieve real address, exact coordinates,
actual device/customer identifier, payload or policy secrets.

Resolve the 14 reusable primitives:

- `synthetic.premises_geometry`, `synthetic.qualification_forecast`: documented
  geometry resolution/uncertainty, source date, applicable candidate and band,
  indoor/outdoor setting, model revision, prediction distribution, forecast
  demand/capacity scenario and authorized abstract service criterion. Material
  or actual CPE placement stays unknown unless independently established.
- `synthetic.fwa_service_binding`, `synthetic.session_path_binding`,
  `synthetic.serving_configuration`: actual effective premise-to-gateway-to-session,
  serving resource and directional path; do not infer from geography or current
  topology. Record measured versus predicted association.
- `synthetic.fwa_service_experience`, `synthetic.radio_quality`,
  `synthetic.delivery_outcomes`: compatible measured RF and useful service
  boundaries, unique eligible exposure, known outcome categories and coverage.
- `synthetic.cell_pm`, `synthetic.scheduler_events`, `synthetic.demand`:
  actual service, demand and resource-time for relevant observed/forecast windows.
- `synthetic.gateway_health`, `synthetic.home_link_quality`,
  `synthetic.transport_quality`: independently qualify non-predicted local and
  path contributions. Link local observations to the same gateway and actual
  measured service boundary; co-location alone is not sufficient.

For e2, `synthetic.corroborate_fwa_qualification` requests support for a qualified
model/observed discrepancy, not proof of poor coverage or a reason to accept/reject
an order. For e3, `synthetic.discriminate_fwa_qualification` independently checks
changed deployment, actual candidate/installation, model/policy revision, load,
metric/endpoint, local/path effects and selective observation. Keep uncertainty
and unmatched cases visible. Compare distributions and qualifying exposure,
not one measurement against an unsupported deterministic estimate.

Return 1 only for independently supported assertion, 0 only for explicit
refutation, omission for unknown. A private harness must resolve actual
authorized connectors, versions, mapping, query and scope checks; the plan
does not implement a model or change acceptance policy.
