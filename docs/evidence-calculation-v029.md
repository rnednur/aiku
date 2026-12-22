# v0.29 — Link adaptation, scheduling and bearer-layer downlink calculations

The v0.28 pilot implemented 12 exact required predicates using seven calculators. This additive release adds 37 predicate routes and 20 calculators: **49 of 140 NR DL throughput predicates (35%), 12 of 34 DL units fully calculable from qualified normalized inputs, and 49 of 3,671 required predicates corpus-wide (1.3%)**. All 3,671 logical routes and 914 draft units remain unchanged. These counts are implementation coverage, not source availability or field diagnostic validation.

## Versioned contract

The [expanded definition](../examples/evidence-calculation-v029/definition.json) is version 0.2.0. It preserves the exact original 12 target pins and seven calculator identities, with new allowlisted operations at version 0.1.0. The original v0.28 definition and four fixtures still run unchanged. Both families use the existing scoped request, compiled-plan and evidence-result contracts, exact rational trace and review-only replay. The original [pilot design](evidence-calculation-v028.md) describes the common validation pipeline.

The expanded synthetic overlay uses 14 normalized source families: seven prior families plus HARQ, control, QoS, RLC, PDCP, flow and path evidence. Every required source is pinned to the appropriate pre-existing logical source contract and exact scope. Only typed normalized, disjoint time-bin observations are accepted; source adapters, real counter mappings, raw trace aggregation, independent qualification and effective configuration reconstruction remain external.

## New exact calculations

| Supported DL unit | Added calculations and evidence semantics |
|---|---|
| Aggressive MCS | `mcs_high`: median scheduled initial MCS index rises with elevated initial decode BLER and stable matched CQI distribution. `bler_high`: increase in observed first-transmission decoding failure fraction. `harq_retx_high`: increased share of PDSCH PRB-symbols spent on retransmissions. |
| Conservative MCS | `mcs_low`: median scheduled MCS index decreases on the same applicable table, with paired qualified goodput. `bler_normal`: initial decode failure fraction stays near approved normal reference. Also reuse matched CQI, demand and goodput. |
| HARQ feedback | `harq_feedback_dtx`: rise in invalid/DTX feedback among expected feedback opportunities. `ul_control_quality_low`: rise in decode failures among observed UL feedback transmissions, independently reconciled. Reuse HARQ retransmission resource share. |
| Scheduler share | `scheduler_share_low`: target-to-peer PRB-symbol service per backlogged bearer-second falls relative to a matched baseline and below the peer comparison limit. `control_headroom`: sustained eligible control-resource headroom. |
| PDCCH pressure | `pdcch_pressure`: rise in occupied/eligible CCE fraction. `grant_wait_high`: increase in median eligible, uncensored grant wait. `prb_headroom`: sustained unused PRB-symbol fraction during independently qualified backlog. |
| RLC retransmission | `rlc_am_retx_high`: rise in retransmitted segment bytes per qualified initial segment bytes. `rlc_am_configured`: effective AM mode independently reconciled with observed bearer mode. |
| RLC reassembly | `rlc_reassembly_expiry_high`: increase in receiver timer expiries per qualified timer start. `rlc_sequence_gaps`: distinct pending sequence positions within a complete qualified receiver observation. |
| PDCP discard | `pdcp_discard_high`: increase in qualified transmitter discard events per eligible SDU. `pdcp_queue_age_high`: increase in median queued SDU age relative to its actual finite discard timer, accompanied by an actual age increase. |
| PDCP reordering | `pdcp_reorder_delay`: increase in complete receiver reordering wait median. `path_delay_imbalance`: increase in median paired arrival difference, reconciled with distinct effective paths and same-bearer SDU-pair lineage. |

The 20 added operations are reused at exact predicate targets; prior goodput, CQI, resource and demand operations are also reused. All required predicates of each listed unit are covered, not just its symptom.

### Qualification boundaries

- All comparisons require compatible context and explicitly qualified observations in each bin. All event denominators and sample support must be sufficient; compare ratios of sums and pooled distributions rather than averaging bin ratios. Unknown outcomes do not count as failures.
- MCS is ordinal and restricted to explicitly applicable indices on an agreed table, not a universal spectral-efficiency value. Aggressive MCS additionally requires the same matched CSI/initial-transmission stratum and reconciled assignment counts. Disagreeing MCS and initial BLER indicators or a changed CQI distribution leave the composite unknown.
- Initial DL decode failure, DTX/invalid feedback, actual UL feedback decoding failure and retransmission resource usage are distinct measurements; they cannot be substituted for one another. Not every DTX is a DL decode failure.
- Scheduler comparison requires independently matched RF and QoS and disjoint resource accounting against available/allocated PRB-symbols. Eligible CCE headroom measures an opportunity pool, not a guarantee that an individual grant could have been scheduled. Incomplete or censored grant-wait records remain unknown.
- RLC retransmitted bytes may exceed initial bytes, so that ratio is not a bounded loss percentage. It requires an independently qualified initial denominator and effective AM applicability. Receiver expiry and pending sequence gaps are separate from transmitter retransmissions; pending positions observed in multiple bins are not summed as unique lost data.
- PDCP age is normalized by the actual effective timer; a change in timer alone is not proof of queued age growth. Timer-relative age is not a discard event. Path comparisons require independently reconciled same-bearer paired arrival records with distinct effective paths and unique lineage tokens across bins/windows. This cannot independently prove that a raw join was valid, or that path imbalance caused reordering.
- Missing or unqualified evidence produces unknown for affected calculations. Malformed typed values, drifting pins or scope violations reject the request. The new criteria and MCS table identities in the fixture are invented examples, not real 3GPP, vendor or operator policy. Approve and version actual criteria only after real definitions and calibration are available.

## Synthetic scenario checks

| Fixture | All required predicates supported |
|---|---|
| [Aggressive MCS](../examples/evidence-calculation-v029/aggressive-mcs.json) | Aggressive MCS only |
| [Conservative MCS](../examples/evidence-calculation-v029/conservative-mcs.json) | Conservative MCS only |
| [HARQ feedback](../examples/evidence-calculation-v029/harq-feedback.json) | HARQ feedback only |
| [Scheduler share](../examples/evidence-calculation-v029/scheduler-share.json) | Scheduler share only |
| [PDCCH pressure](../examples/evidence-calculation-v029/pdcch-pressure.json) | PDCCH pressure only |
| [Bearer impairment](../examples/evidence-calculation-v029/bearer-impairment.json) | RLC retransmission, RLC reassembly, PDCP discard and PDCP reordering |
| [Incomplete](../examples/evidence-calculation-v029/incomplete.json) | None; missing HARQ/path sources leave seven predicates unknown |

See the [expected summary](../examples/evidence-calculation-v029/expected-summary.json) for each target state. Synthetic support is not a proven cause or a unique diagnosis. Overlapping hypotheses are intentionally preserved.

## Reproduce locally

After installing the package:

```sh
python scripts/build_dl_calculation_v028.py --check
python scripts/build_dl_calculation_v029.py --check
aiku calculate-evidence \
  --definition examples/evidence-calculation-v029/definition.json \
  --snapshot examples/evidence-calculation-v029/aggressive-mcs.json \
  --overlay examples/evidence-calculation-v029/overlay.json \
  --request examples/evidence-calculation-v029/request.json \
  --pack knowledge/packs/nr-dl-throughput \
  --bindings examples/evidence-bindings/nr-dl-throughput-v023-catalog.yaml \
  --capabilities examples/capabilities/telecom-v0.9.yaml
```

The report contains 49 typed predicate results, their calculation traces and the existing review-only candidate replay. Change the snapshot to explore the other scenarios. Collection and execution are never authorized. There are no live connectors, vendor data, executable network changes or production diagnostic accuracy claims.
