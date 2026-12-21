# Synthetic recipe: qualified QoS packet delay budget exceedance

**Recipe:** `synthetic.qos_pdb_gap`, version 0.1.0.
**AIKU:** `qos.lat.pdb-exceedance`, revision 0.12.0.
**Binding:** `synthetic.qos.pdb`, version 0.1.0.
**Catalog:** `synthetic.telecom.data-capabilities`, version 0.2.0.

Illustrative OKF-style metadata contract only. No OKF adapter, actual source
connector, packet-content collection, active probing or query is implemented.

## Scope and acquisition

Use authorized pseudonymized session scope, direction and a common half-open
time interval. Match actual effective QoS flow/bearer mapping and profile
revision, packet observation boundaries, measurement-clock uncertainty and
traffic eligibility before comparison. Never assume a QCI equals a 5QI or
that a local 5QI label alone identifies the effective profile. Preserve known
and unresolved observations, late versus lost packets, exposure and coverage.

Resolve six reusable **primitive** capability contracts:

1. `synthetic.qos_profile` — actual effective QoS characteristics, applicable
   class namespace, PDB/PER criteria, resource type, rate and applicable
   burst/averaging conditions.
2. `synthetic.packet_delay_observations` — existing qualified directional
   timing metadata, boundary pair, clock quality, population and delivery/
   censorship accounting.
3. `synthetic.bearer_inventory` — actual resource mapping and effective interval.
4. `synthetic.demand` — eligible, conformant traffic exposure and known coverage.
5. `synthetic.delivery_outcomes` — unique packet delivery and unknown/late/lost
   distinctions rather than summing repeated observations.
6. `synthetic.scheduler_events` — matched opportunities and allocations for
   radio-service context; a scheduler association is not a causal proof.

The final four already exist in the public multi-connectivity collection.
Bearer inventory and delivery outcomes are also used by the voice recipe.

For `e2`, the composite `synthetic.corroborate_qos_pdb` proposes a scoped flag
only when independent directional timing, boundary and effective profile
evidence corroborates the qualified budget comparison. For `e3`,
`synthetic.discriminate_qos_pdb` separately checks incompatible measurement
scope, RTT/application delay, nonconforming traffic, permitted profile
exceptions and incomparable statistics. The QoS PDB is a scoped characteristic,
not a universal end-to-end SLA or proof of radio causality. Scope the applicable
EPS or 5GS reference path and release; never extrapolate a measured subpath to
the complete path without evidence. Do not treat missing samples as failures.

Return normalized flag 1 only for independently supported evidence, 0 only
for explicit refutation, and omit unknown. An operator's harness must resolve
actual connectors, authorize access, enforce source/scope semantics, perform
the quality checks and supply reviewed provenance. The illustrative planner
does not acquire data, evaluate raw measurements or authorize action.
