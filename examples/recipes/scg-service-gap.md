# Synthetic recipe: SCG active but no useful data

**Recipe:** `synthetic.scg_service_gap`, version 0.1.0.
**Binding:** `synthetic.mc.evidence`, version 0.1.0.
**AIKU:** `nr.mc.scg-active-no-data`, revision 0.10.0.

This is illustrative OKF-style Markdown, not a verified OKF schema, registered
capability, executable query, or connection to a data source.

## Inputs

Resolve the approved scope in the harness: a synthetic session token, actual
cell-group identity, direction, and half-open observation time window. Establish
actual architecture, SCG activation and bearer eligibility. With real data, use
only authorized pseudonymized metadata and independently verified definitions.

## Evidence acquisition (conceptual, read-only)

1. `synthetic.bearer_inventory`: establish actual bearer type and leg placement
   at the time of the symptom, including eligible secondary-routed traffic.
2. `synthetic.demand`: establish independently attributable pending demand for the
   bearer and direction. Do not treat no records as zero demand.
3. `synthetic.scheduler_events`: obtain actual eligible grants and resource-time
   for the secondary group, respecting control/carrier identity and state.
4. `synthetic.delivery_outcomes`: obtain uniquely delivered payload and verified
   lower-layer outcomes. Separate configured resources, duplicate bytes and
   retransmissions. Align clocks, identities and coverage before joining.
5. For **e2**: use the matched bearer, queue, grant and delivery history to
   discriminate routing versus radio service. For **e3**: check MCG-only paths,
   absent eligible backlog, intentional scheduling, duplication and unknown leg
   attribution. The same datasets can support multiple evidence requests, but a
   reused dataset is not independent corroboration.
6. If a required join, source definition, time alignment or qualifying exposure
   cannot be verified, leave the applicable metric absent. Record a reason; never
   manufacture a zero or favorable flag.

## Outputs and audit

Return separately evaluated normalized flags for the exact requested metric,
timestamp, unit and stable source/trace reference, or omit unresolved flags.
Refutation is 0, supported proposition is 1, unknown is omitted. An independently
governed harness holds provenance, source/schema revisions, query fingerprint,
scope, row counts, freshness, completeness, derivation/recipe version and action
policy. A valid planner binding does not grant access or authorize a network
action. Never collect keys, credentials, packet payload or subscriber identifiers.

For a purely synthetic scenario only, supply the completed synthetic fixture
from the pack after the plan. This tests reassessment, not real data integration.
