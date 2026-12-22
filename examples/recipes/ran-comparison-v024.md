# Mobility, capacity, reliability and HARQ comparison recipes (draft)

These exact recipe identities extend the [shared v0.23 comparison recipe contract](ran-comparison-v023.md) with domain qualifiers. All use version 0.1.0 and the same normalized comparison scope. They are metadata contracts, not implementation of a calculation, query, policy or executor.

| Recipe ID | Domain qualification |
|---|---|
| synthetic.ran_comparison_recipe.mobility | Establish eligible directed relation, measurement/event identity and applicable procedure stages. Separate preparation, command delivery, synchronization, random access, completion and path switch; absent records are unknown. |
| synthetic.ran_comparison_recipe.capacity | Reconcile eligible demand, actual usable directional opportunity, scope, unique useful delivery and non-overlapping costs. Nominal idle resource is not usable headroom; explicit admission evidence is required for denial. |
| synthetic.ran_comparison_recipe.reliability | Qualify actual stage, eligible attempts/outcomes and service boundary. Check coverage, authoritative alarm state, relevant interface or shared dependency and alternative explanations; no inference from alarm severity alone. |
| synthetic.ran_comparison_recipe.harq | Preserve exact directional TB/process/new-data/repetition/resets, actual eligible opportunities and codeword/RV/feedback lineage. Separate missing transmission, decode outcome and feedback loss, and account for observation censoring. |

Every evidence route references an exact capability and output. Follow the independent, tri-state output convention: emit 1 only where the predicate is supported, 0 only where it is explicitly refuted, otherwise omit the metric and retain missingness. Do not use the symptom as proof of a mechanism, join by approximate scope, double-count retransmissions across layers, or treat missing traces as failure. A procedure-specific predicate may require data the generic symptom does not. Actual computations, thresholds, vendor counters, storage/connector mapping, authorization and execution remain outside these contracts.
