# Synthetic recipe: qualified UPF forwarding impairment

**Recipe:** `synthetic.upf_forwarding_gap`, version 0.1.0.
**AIKU:** `net.path.upf-forwarding-gap`, revision 0.13.0.
**Binding:** `synthetic.upf_forwarding_gap.binding`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.3.0.

Illustrative OKF-style metadata only. No actual UPF query, PFCP operation,
packet probe, command, state change or classifier is implemented.

## Scope and reusable capabilities

Require pseudonymized session and actual directional path tokens, common
half-open interval, effective UPF role (including any branch/anchor), eligible
forwarding disposition, actual ingress/egress boundaries and known coverage.
N3/N9/N6 labels alone do not establish the actual traversed path. Do not use
real tunnel identifiers, network addresses, packet payloads or credentials.

Ten primitive contracts:

1. `synthetic.session_path_binding`, `synthetic.path_interface_inventory`
   and `synthetic.transport_quality` — verify actual path, role and relevant
   adjacent transport boundary quality, not just current topology or probes.
2. `synthetic.core_user_plane_events` — qualified effective UPF rule,
   lifecycle, disposition and processing/boundary metadata; distinguish
   control-side result from applied state and independently verified delivery.
3. `synthetic.qos_profile`, `synthetic.session_resources` and
   `synthetic.bearer_inventory` — effective session/flow mapping, class profile,
   authorized policy and verified resource scope.
4. `synthetic.demand`, `synthetic.delivery_outcomes` and
   `synthetic.packet_delay_observations` — matched active demand, unique
   ingress/eligible egress and late/lost/censored accounting with clock quality.

For `e2`, `synthetic.corroborate_upf_forwarding` reconciles verified ingress,
applicable disposition and expected egress, independent applied-state and
resource telemetry, and qualified unique delivery. It localizes a contribution
rather than asserting CPU pressure, a defective rule or a unique root cause.

For `e3`, `synthetic.discriminate_upf_forwarding` checks intended gating,
policing or buffering, anchor/route change, incomplete coverage, misattribution
from neighboring radio/transport boundaries and unknown packet linkage. Keep
unknown scope or disposition explicit. Confirmed control state does not by
itself prove the data plane works; lack of an alarm is not proof of health.

Return 1 only for independently established support, 0 only for explicit
refutation and omit unresolved. Any actual execution, access authorization,
query budgets, source revision, identity linkage and quality review remain
operator-harness responsibilities; the public evidence planner is inert.
