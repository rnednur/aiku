# Synthetic recipe: distinguish local Wi-Fi from cellular WAN delivery

**Recipe:** `synthetic.fwa_home_wifi_boundary`, version 0.1.0.
**AIKU:** `fwa.exp.home-wifi-bottleneck`, revision 0.14.0.
**Binding:** `synthetic.fwa_home_wifi_boundary.binding`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.4.0.

Illustrative OKF-style metadata only. No real gateway management, client scan,
active speed test, payload, actual endpoint addresses or configuration change.

Scope the same authorized pseudonymized premise/gateway, local link, actual
session/cell/path, direction and common qualifying window. Verify the actual
local client-to-gateway topology (including mesh or wired segments), local-link
association, WAN session mapping and independently qualified active traffic.
A gateway reporting strong cellular RSRP does not prove good WAN delivery;
a Wi-Fi PHY link-rate or one application speed test does not prove useful service
at either boundary. No personal device, MAC, SSID or real destination is used.

Eleven primitive contracts:

1. `synthetic.fwa_service_binding`, `synthetic.session_path_binding` and
   `synthetic.bearer_inventory` — actual effective premise/gateway/session, cell
   and path/bearer relation, boundary roles and direction.
2. `synthetic.home_link_quality`, `synthetic.gateway_health` — observed
   local link/association/backhaul and gateway state, airtime/retry/capability
   and forwarding context; establish local link-to-gateway identity, never
   assume all clients or devices at a premise share the same path.
3. `synthetic.fwa_service_experience`, `synthetic.demand` and
   `synthetic.delivery_outcomes` — eligible comparable local and cellular
   WAN outcome scope, demand, protocol/endpoints, known versus unresolved.
4. `synthetic.radio_quality`, `synthetic.radio_delivery_attempts`,
   `synthetic.transport_quality` — independently qualify observed radio/WAN
   context and mapped path service rather than assuming healthy service from
   absent alarms.

For e2, `synthetic.corroborate_fwa_home_wifi` requests support for a verified
local wireless contribution while matched observed WAN service is qualified.
For e3, `synthetic.discriminate_fwa_home_wifi` checks incompatible endpoints
and load, wired/client/application limit, misattributed radio/transport
impairment and missing coverage. Coexisting separately localized issues
remain explicit; if the WAN/local measurement is absent, abstain.

Return 1 only when independently supported; 0 only when explicitly refuted;
omit unknown. The operator harness resolves approved data sources and verifies
semantic joins, scope authorization, actual measurement accuracy and provenance.
