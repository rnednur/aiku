# v0.42 — Complete NR capacity calculation routes

Capacity family definition 0.15.0 completes all 192 required logical predicate routes in the 48-hypothesis capacity pack. It adds 32 exact routes and 24 distinct calculator identities while preserving all 160 prior pins, including the shared resource/service discrepancy symptom. No changes to the underlying knowledge pack, evidence contracts, predicate wording or catalog are required.

| Hypothesis | Observation | Corroboration and discriminator |
|---|---|---|
| Cohort mix | Aggregate useful bits per allocated resource change with the actual eligible device/RF/service resource mix | Reweight reference within-stratum productivity by current resource exposure, reconcile aggregate and bound within-stratum change; reject measurement inconsistency or genuine within-stratum degradation |
| Directional mismatch | Primary direction has sustained backlog and pressure while the paired opposite direction has headroom | Reconcile effective directional allocation, eligible workload and delivered service; check independently qualified potentially transferable idle subset, interference and synchronization |
| Efficiency residual | Observed distinct useful bits per allocated resource diverge from existing approved matched model expectation | Conserve resource/payload ownership, first versus physical repeat allocation, and matched rank/MCS/device-stratum reference; independently reconcile the same benchmark and check calibration/units |
| Spillover | Source availability/service constraint worsens while neighbor demand, backlog and utilization rise | Reconcile distinct incoming migrated workload with matched source release and directed completed mobility outcomes; distinguish native growth, common demand events, reporting changes and already-loaded neighbors |
| Denominator change | Reported utilization rises despite stable absolute allocation, actual utilization and demand | Reconstruct reported and normalized ratios from exact numerator and respective denominator; check actual effective usable exposure against independently qualified availability/configuration |
| Aggregation alias | An apparently moderate aggregate conceals highly utilized fine resource-time strata | Reconstruct weighted aggregate from complete disjoint resource-time exposure; rule out actual demand spike, capacity loss and changed definitions |
| Headroom residual | Observed achievable additional useful service margin diverges from existing approved matched prediction | Reconcile actual eligible spare exposure, independently qualified marginal useful productivity and actual unmet demand; check model calibration, scope and incomplete demand |
| Capacity regression | Qualified observed service margin declines after a verified relevant effective-time change, relative to an unaffected control | Compare actual documented resource, efficiency or queue mechanism with matched demand/control evidence; distinguish concurrent outages, cohort/demand changes, seasonality and counter semantics |

## Calculation boundaries

All records are invented, independently qualified normalized observations. Every route checks the existing exact source/predicate/version pins, scope, matched context, unique per-bin lineage, complete outcomes, unit semantics and applicable denominators. Missing, unresolved or contradictory accounting is **unknown**, never a refutation produced by treating missing data as zero. The shared symptom indicates an independently qualified resource/service expectation discrepancy, not a network fault. The inherited illustrative thresholds are not standardized definitions or operator policies.

### Composition and direction

The cohort calculation uses two complete, mutually exclusive, independently qualified strata with resource-exposure weights. Useful bits are distinct at the same boundary. The aggregate is the weighted stratum productivity; the counterfactual descriptive reweighting uses **only reference within-stratum productivity** and current observed actual resource weights. Stable within-stratum productivity and a small remaining residual are separately checked. This is a composition decomposition, not a causal device/RF attribution or a prediction under a network change.

Paired direction records explicitly declare which is the primary requested scope (DL or UL), and order all usable resource, allocation, exposure, demand and delivered data primary then opposite. They are independently established matching observations; opposite direction counters cannot silently masquerade as primary counters. Resource headroom and shortfall are calculated separately in each direction, never pooled across unlike DL/UL opportunity definitions. Discriminator transferability is an independently qualified subset of the idle opposite exposure, not an automatic mapping of secondary resources into primary capacity. Neighbor synchronization and interference constraints are explicit. No TDD or other configuration recommendation is generated.

### Residuals

Efficiency refers to useful bits per allocated PRB-symbol, not ideal spectral efficiency or an inferred physical-layer transport block size. The expected efficiency is from an existing approved independently qualified comparison artifact, with exact reference identity and expected quantity reconciled across independent records. The corroboration requires two homogeneous rank/MCS/device strata with actual first and repeat resource separated and actual delivered bytes conserved, and an independently qualified per-first-resource reference efficiency. The normalized expectation is the sum of reference efficiencies times actual first-transmission exposure divided by total actual allocated exposure. It must match the same approved expectation. Applicable data-MCS table entries and layer eligibility are prequalified upstream, not derived from the index ranges. Existing model-validation observations and matched unit/boundary verification are necessary; no simulation or prediction is executed.

The headroom margin is the independently observed attainable **additional** distinct useful bytes over the matched observation under actually eligible opportunity and remaining demand, not nominal idle PRBs, peak capacity, or an algebraic negative demand margin. For corroboration, it must reconcile to the smaller of unmet eligible bytes and independently qualified marginal productivity times eligible spare resources divided by eight. Predictions in both residual families are existing qualified inputs, not generated by the engine. A high residual is descriptive evidence of remaining discrepancy, never itself a diagnosis. Zero/nonpositive reference predictions cannot support a relative-residual claim.

### Migration, denominator and aggregation

Spillover uses directed, matched before/after demand and a conserved native/migrated workload partition. Matched actual distinct migrated bytes entering the target must equal independently reconciled corresponding source releases; completed mobility outcomes and migration-byte presence must agree. The proportion of net demand increase may exceed one if native demand falls; it is not a probability. Neither co-occurrence nor neighbor load alone establishes migration.

The denominator comparison reconciles actual resource-accounting records with the reported numerator and denominator. It distinguishes a reporting/normalization discrepancy under stable actual usable exposure from a real resource loss. A reported ratio must reconstruct exactly from its recorded numerator/denominator; real rounding and other reporting semantics need upstream normalization, not unqualified equality assumptions.

Fine-grain aggregation uses complete disjoint opportunity strata (subintervals or layers) with resource-time exposure already integrated into the PRB-symbol denominator. The weighted aggregate is total allocated divided by total available, not the unweighted mean of percentages or an additional time multiplication. The high-utilization exposure share can reveal sustained or intermittent concealed pressure even if the weighted summary is correct. It is not direct proof of congestion or harmed users.

### Change comparisons

A relevant effective-time record must be independently verified and bracketed by the before/after observations; the mechanism class must be specified and limited to actual resource exposure, qualified productivity or queue pressure. The separately qualified unaffected control scope must remain comparable on observed margin, resources, workload, efficiency and backlog. Mechanism-specific arithmetic must line up with the documented mechanism. A matched comparison after a change is not causal proof; latent confounders and field validation remain necessary. No intervention, rollback execution, collection or policy recommendation is authorized.

## Completion milestone

| Scope | Implemented required routes | Fully implemented units | Calculator identities |
|---|---:|---:|---:|
| NR DL throughput | 140/140 (100%) | 34/34 | 74 |
| NR UL throughput | 203/203 (100%) | 48/48 | 105 |
| NR capacity | 192/192 (100%) | 48/48 | 147 |
| Combined three packs | 535/535 (100%) | 130/130 | 326 |
| Entire corpus | 535/3,671 (14.6%) | 130/914 (14.2%) | 326 |

Capacity has 34 logical synthetic source families. The [13 synthetic scenarios](../examples/evidence-calculation-v042/expected-summary.json) include eight newly isolated hypotheses, two historical cases, normal DL and UL, and incomplete capture. Tests verify exact required target-set equality across all three packs as well as standalone prior replay, contradictory accounting, scope and confounder cases. 100% is logical calculation implementation coverage within these packs, **not** production source availability, correctness of proprietary counter mappings, physical validation, diagnostic accuracy or authorization. Operator data, vendor documentation, approved qualification and field evaluation are the subsequent integration work.

```sh
python scripts/build_capacity_calculation_v042.py --check
aiku calculate-evidence \
 --definition examples/evidence-calculation-v042/definition.json \
 --snapshot examples/evidence-calculation-v042/efficiency-residual.json \
 --overlay examples/evidence-calculation-v042/overlay.json \
 --request examples/evidence-calculation-v042/request-ul.json \
 --pack knowledge/packs/nr-capacity \
 --bindings examples/evidence-bindings/nr-capacity-v024-catalog.yaml \
 --capabilities examples/capabilities/telecom-v0.10.yaml
```

The report returns 192 exact typed traces and review-only assessment; collection and execution authorization are false.
