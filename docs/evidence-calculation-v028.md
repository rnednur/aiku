# v0.28 — Deterministic synthetic downlink evidence calculation

The v0.27 release completed **logical** routes for 3,671 required predicates in 914 draft units. Logical completeness does not calculate an assertion, make data available, validate a vendor mapping, or establish diagnostic accuracy. This additive release implements a small, falsifiable pilot: 12 exact required predicates across three existing NR DL throughput units, with seven reusable versioned calculators. All previous knowledge units, source contracts, capability versions and evidence mappings are unchanged.

## Pipeline and provenance

```text
Exact unit / predicate / catalog / capability / recipe / source pins
  -> explicit synthetic overlay + request
  -> existing compile_plan (request and plan hashes, exact scope)
  -> versioned calculation definition + scoped typed synthetic snapshot
  -> independent qualification + allowlisted arithmetic
  -> typed evidence-results envelope (supported | refuted | unknown)
  -> existing replay_results (true | false | unknown per required predicate)
  -> review-only candidate assessment and calculation trace
```

[Definition](../examples/evidence-calculation/definition.json) pins the exact prior v0.9 catalog and v0.23 overlay routes, per-target predicate and capability content digests, source contract digests, synthetic overlay digest, explicit calculator IDs/versions and versioned **illustrative** criteria. The [synthetic overlay](../examples/evidence-calculation/overlay.json) provides invented typed field mappings; it is not a vendor schema. The [request](../examples/evidence-calculation/request.json) enumerates every pilot predicate with one exact scope. Incoming snapshots pin the recomputed plan digest and definition digest. Each source has its exact contract/version, scope, observed-at time, trace token and typed records. The report records the plan, definition and snapshot digests, source digests, calculator pins, exact rational measurements plus rounded display values, criterion, result state and reason. The result envelope is compatible with the existing integration replay contract.

These digests provide deterministic identity and drift detection, not signatures, independent measurement truth, or authorization. The implementation contains no SQL, connector, arbitrary expression evaluator, dynamic code loader, probe, network-change path, causal inference or policy execution.

## Pilot and calculation semantics

| Calculator | Metric | Qualified arithmetic |
|---|---|---|
| throughput_drop | dl_throughput_below_baseline | Decimal Mbit/s = 8 × sum of distinct useful DL payload bytes / sum of eligible active-bearer seconds / 10^6; compare current/reference fractional decline. No average of per-bin throughputs. |
| slot_fraction_drop | dl_symbol_fraction_low | Ratio of sums of usable DL symbols to qualified candidate symbols; compare relative current/reference decline. Validate compatible symbol denominator and actual opportunities. |
| resource_saturation | prb_saturated | Ratio of allocated to available PRB-symbol units in each bin; fraction of all eligible current bins meeting both the backlog and resource pressure criteria. Require sustained qualified backlog separately. No pooled mean or single peak substitution. |
| sustained_demand | demand_present | Per-bin independently observed backlogged eligible bearer-time fraction, then sustained-bin fraction. Refute this pilot criterion only with qualified complete observation and explicitly absent controlled-transfer alternative. Never start a test transfer. |
| cqi_normal | cqi_good | Compare pooled 16-bin CQI empirical cumulative distributions on matched CQI table/BWP/RF context against approved normal reference. Maximum absolute CDF difference tests distribution stability, not good RF from an absolute CQI index. |
| cqi_downshift | cqi_low | Increase in qualified share below the declared CQI index and drop in empirical lower median; require both indicators to agree, otherwise unknown. Match actual configuration and table. CQI is ordinal. |
| rsrp_drop | rsrp_low | Median of qualified dBm samples per matched current/baseline population. Compare decline in dB; verify same reference-signal type and independent spatial/band/device qualification. No sum/average of logarithmic powers as watts. |

Targets are `nr.dl.prb-congestion`, `nr.dl.dl-slot-scarcity` and `nr.dl.weak-coverage`. All four required predicates of each are explicitly pinned. Reused calculators are evaluated at each exact predicate/route; output for one cannot blindly substitute for another. A supported unit means all its required flags are supported for this synthetic case; it is not verified root cause or elimination of competing causes.

The closed analysis windows are exactly partitioned into fixed disjoint half-open bins [start,end); current and earlier baseline have equal duration, and data must match the whole comparison scope (including anchor, cohort, measurement context, direction, areas and windows). Ratios use exact rational arithmetic until presentational rounding. All input quantities are explicitly typed with units. Available PRB-symbols must not be zero, time denominators must be positive, and bounded ratios require the numerator not to exceed the denominator. Sample support is checked per bin, not just pooled. Minimum positive scalar time resolution in this pilot is one microsecond. Raw aggregation, cohort matching, payload deduplication, overlap accounting, counter reset handling, scope transformation, source availability and eligibility attestation are external responsibilities. A declared qualified record is not independently verified truth.

## Illustrative criteria, not network policy

The synthetic definition uses three five-minute bins per 15-minute window, at least 10 eligible throughput sample records and six RF samples per bin. The example criteria are intentionally chosen for reproducible demonstration, not 3GPP standards, vendor defaults, or deployment advice: 20% relative goodput decline, 66% sustained-bin fraction, 90% per-bin resource utilization, 70% per-bin backlogged-time fraction, 20% relative usable-DL-symbol fraction decline, maximum CQI CDF distance 0.10, share below index 8 increasing by 0.20 and median CQI decline of two indices, six dB median RSRP decline. Use a new approved criteria version and regenerate the definition/snapshot pins when experimenting with different criteria. Before real use validate scope, semantics, sampling bias, comparator, false-positive/negative rates and operating thresholds.

## Scenario fixtures

| Synthetic case | All required predicates supported | Other interpretation |
|---|---|---|
| [Congestion](../examples/evidence-calculation/congestion.json) | PRB congestion | Goodput 40 vs 80 Mbit/s, high sustained backlog and PRB use; slot decline and RF degradation not supported by the supplied criteria. |
| [Coverage loss](../examples/evidence-calculation/coverage.json) | Weak coverage | Same throughput deficit with weaker RSRP and shifted CQI; resource saturation refuted under qualified matched demand. |
| [Slot scarcity](../examples/evidence-calculation/slot-scarcity.json) | DL slot scarcity and PRB congestion | Both hypotheses remain supported. Do not declare a unique cause. |
| [Missing RF](../examples/evidence-calculation/incomplete.json) | None | Three RF-dependent predicates remain unknown while other qualified observations are retained. |

See [expected state summary](../examples/evidence-calculation/expected-summary.json) for every target's state. These are engineered examples, not a benchmark of field diagnostic accuracy.

Missing source/field/bin, unqualified or stale observations, zero denominator, conflicting distributions and unmatched measurement context yield unknown only for affected calculations. Structurally malformed value/unit, duplicate records, out-of-window bins, scope/contract mismatches, stale pins or arbitrary calculator substitutions reject the malformed request. The result state never changes to false merely because evidence was unavailable.

## Run locally

After installing the package:

```sh
python scripts/build_dl_calculation_v028.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation/definition.json \
  --snapshot examples/evidence-calculation/congestion.json \
  --overlay examples/evidence-calculation/overlay.json \
  --request examples/evidence-calculation/request.json \
  --pack knowledge/packs/nr-dl-throughput \
  --bindings examples/evidence-bindings/nr-dl-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
python -m unittest discover -s tests -p 'test_calculation.py' -v
```

The command returns report JSON, including a separable `evidence_results` object for existing replay and a replay assessment; no source is called. `calculation-definition.schema.json` and `calculation-snapshot.schema.json` describe the input envelopes. Existing `evidence-results.schema.json` validates interoperable output. The typed source-field specifications and allowlisted calculators are implemented in `src/aiku/calculation.py`.

This is a reference family, not a universal DSL or a calculation for all 3,671 logical routes. Expand selectively (HARQ/initial decode outcomes, scheduler allocation and RLC/PDCP goodput, followed by UL) with explicit subject matter review, synthetic adversarial fixtures and independent test oracles. Later private vendor and operator definitions, metadata, access rights and real qualified observations are still indispensable.
