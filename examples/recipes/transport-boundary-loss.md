# Synthetic recipe: qualified transport-boundary packet loss

**Recipe:** `synthetic.transport_boundary_loss`, version 0.1.0.
**AIKU:** `net.path.transport-boundary-loss`, revision 0.13.0.
**Binding:** `synthetic.transport_boundary_loss.binding`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.3.0.

Illustrative OKF-style Markdown. No actual adapter, data table, query, probe
generation, interface change or automatic loss classifier is implemented.

## Scope and reusable capabilities

Use the same pseudonymized session token, actual directional path token and
half-open observation window. First resolve the actual historical bearer or
flow path, endpoints, route revision and applicable service/class eligibility.
Do not infer a transport path from serving cell identity or a current topology
snapshot alone. Multiple paths, handovers and unresolved mapping must be explicit.

The nine primitive contracts are:

1. `synthetic.session_path_binding` — verified effective-time service-path
   relation; qualify identity, role, direction, interval and coverage.
2. `synthetic.path_interface_inventory` — actual logical/physical dependency
   and interface/queue/class mapping; preserve observed versus inferred path.
3. `synthetic.interface_traffic_events` — matched interface service, errors,
   queue and discard context with counters, resets and coverage.
4. `synthetic.transport_quality` — existing authorized path measurements,
   timing/loss semantics and scope. TWAMP/STAMP/OAM alone is not proof of
   customer service loss or actual representative path.
5. `synthetic.delivery_outcomes` and `synthetic.packet_delay_observations` —
   qualify matched unique send, delivery, late, loss and unresolved samples
   between actual service boundaries, with clock and timeout semantics.
6. `synthetic.bearer_inventory`, `synthetic.demand` and
   `synthetic.radio_delivery_attempts` — actual bearer, eligible traffic
   exposure and radio delivery context, not assumptions from utilization.

For `e2`, `synthetic.corroborate_transport_boundary` requires scoped actual
unique packet delivery accounting and independent interface/path evidence
supporting loss between the observed boundaries. Report localized loss with
known exposure separately from its specific causal mechanism.

For `e3`, `synthetic.discriminate_transport_boundary` checks legitimate
late delivery, incomplete coverage, intended policy drops, path transitions and
misattribution of losses outside the segment. Coexisting radio/core impairments
may occur; the assertion localizes only the verified segment. Do not infer
healthy nonobserved domains or treat a missing packet record as confirmed loss.

Return normalized 1 only when independently supported, 0 only when explicitly
refuted; omit unknown. The harness must independently resolve authorized
connectors, consent/scope, schema versions, timestamps, joins, quality and
provenance. No actual source connection, raw identifier or user payload is used.
