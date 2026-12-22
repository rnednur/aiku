# Multiconnectivity, QoS/latency and transport/core draft recipe contracts

These new version-0.1.0 identifiers extend the [v0.24 comparison contracts](ran-comparison-v024.md) with domain qualifiers. They are logical review-only contracts, not query, calculation, policy or executor implementations. Some predicates still use original v0.1–v0.3 catalog recipes and their separately pinned scope. Never substitute this normalized scope for a historical route.

| Recipe ID | Domain-specific evidence qualification |
|---|---|
| synthetic.ran_comparison_recipe.multiconnectivity | Establish actual architecture, direction, effective cell group/carrier state, UE capability, role and bearer/leg mapping. Separate configured, active, eligible, scheduled and uniquely delivered states; distinguish duplication, forwarding, retransmission and service continuity. |
| synthetic.ran_comparison_recipe.qos_latency | Resolve scoped EPS/5GS flow or bearer and actually applied class/profile, allowed treatment, boundary and eligible demand. Qualify direction, time/clock, unique delivery, deadline and censoring definitions. Do not treat a numeric identifier as a guarantee or use RTT as one-way delay. |
| synthetic.ran_comparison_recipe.transport_core | Establish effective actual historical directional service path/segment, tunnel or core procedure, role, boundary observations and time alignment. Distinguish stage/association health, queue/discard, intentional enforcement, shared dependency, policy, external path and unavailable observation. |

Per capability, evaluate each predicate's own exact metric and description. Emit 1 only if independently supported, 0 only when explicitly refuted, otherwise omit and retain missingness. Do not infer a physical table from a source name, a missing packet from a collection gap, or a cause from timing correlation alone. Independently validate privacy, actual source rights, scope transformations, denominators, clock uncertainty, field semantics and derived calculations before any private use. No collection or execution authority is implied.
