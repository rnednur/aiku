# IMS voice, FWA, geospatial and energy comparison recipe contracts

These version-0.1.0 recipe identities extend the [v0.25 comparison contracts](ran-comparison-v025.md) with domain qualifiers. They are logical review-only contracts, not query, calculation, policy or executor implementations. Historical recipes retain their exact pins and scopes.

| Recipe ID | Domain evidence qualification |
|---|---|
| synthetic.ran_comparison_recipe.ims_voice | Qualify applicable IMS access/registration stage, branch, actual dialog and directional media boundary, codec/quality definition, chronology and independent delivery. Separate signaling failure, media fault, intentional disposition and unknown capture. |
| synthetic.ran_comparison_recipe.fwa | Qualify actual installation and serving configuration, eligible demand, device capability, LAN/WLAN, gateway/WAN and external boundaries; retain scenario assumptions and measured-versus-predicted distinction. |
| synthetic.ran_comparison_recipe.geospatial | Qualify reference system, geometry vintage, assignment uncertainty, grain, matched support and exposure; independently reconcile overlaps and deduplicate, distinguish privacy suppression from observed zero, and validate spatial holdout independence and model targets. |
| synthetic.ran_comparison_recipe.site_energy | Match physical meter and asset hierarchy, energy direction, cadence and units, nonoverlap, actual availability and eligible delivered service. Preserve protected coverage, baseline, scenario horizon, cost/benefit boundary and uncertainty; do not infer a saving or capacity from low demand alone. |

Each exact output is independent: emit 1 only with independently qualified support for that predicate, 0 only with explicit refutation, otherwise omit and record missingness. Validate provenance, rights, raw definitions, grain and scope transforms separately. Do not infer a physical table, execute a query, collect data or change network state from these contract names.
