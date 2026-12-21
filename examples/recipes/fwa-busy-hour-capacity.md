# Synthetic recipe: qualify busy-hour radio service pressure for FWA

**Recipe:** `synthetic.fwa_busy_hour_capacity`, version 0.1.0.
**AIKU:** `fwa.exp.busy-hour-capacity`, revision 0.14.0.
**Binding:** `synthetic.fwa_busy_hour_capacity.binding`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.4.0.

Illustrative OKF-style metadata, not an admission-control decision or capacity
optimizer. No actual queries, traffic generation, subscriber changes or commands.

Use consistent authorized premise/gateway/local-link/session/cell/path tokens
and actual direction/window. Resolve the effective serving resource group and
qualified active demand, reference and busy windows. Compare compatible
device/installation, radio quality and service-policy/measurement cohorts.

Fourteen primitive contracts:

- `synthetic.fwa_service_binding`, `synthetic.session_path_binding`,
  `synthetic.fwa_service_experience`: actual effective serving/session/path
  and premise-boundary service association, measurement method, known eligible
  time and comparable busy/reference observations.
- `synthetic.cell_pm`, `synthetic.scheduler_events`, `synthetic.demand`,
  `synthetic.radio_quality`, `synthetic.radio_delivery_attempts`,
  `synthetic.delivery_outcomes`: resource pressure, eligible backlog/activity,
  actual opportunities/grants, RF context, recovery and unique delivery.
  Distinguish nominal capacity, actual granted resource and useful service.
- `synthetic.qos_profile`: verified actual effective traffic policy, rate or
  class limitation; compare applicable service characteristics, not plan labels.
- `synthetic.gateway_health`, `synthetic.home_link_quality`,
  `synthetic.transport_quality`, `synthetic.core_user_plane_events`:
  independent boundary and device evidence, including potential local or
  nonradio constraints, using actual effective mapping and known coverage.

For e2, `synthetic.corroborate_fwa_busy_hour` requests matched observed service
shortfall with independently qualified shared demand and usable radio service
pressure. For e3, `synthetic.discriminate_fwa_busy_hour` checks RF/mix change,
rate profile, local and transport/core attribution, measurement and eligible
demand/coverage. High averaged utilization alone cannot establish customer
service impairment or prove headroom for a future installation.

Normalize support 1, explicit refutation 0 and omit unresolved. Future
qualification/admission rules, business priority, forecasting, joins and data
access remain operator governed. No actual capacity calculation or optimization
is performed by the reference planner.
