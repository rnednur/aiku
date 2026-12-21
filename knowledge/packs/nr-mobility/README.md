# NR mobility and handover research pack (v0.6.0)

60 draft hypotheses across six mechanism groups. Every unit has three case-specific composite evidence requests, a shared symptom, competing hypotheses, provenance, a read-only investigation and validation criterion. No vendor-specific configuration, live access or changes. The 184 flag definitions include the shared symptom and three research controls.

The public references establish procedures and measurement semantics, not the authored diagnostic rules. Release-specific feature support, UE state, RAT, measurement quantity, trace completeness, directed full identities and eligible attempt denominators must be verified. A mobility failure is not automatically a radio link failure, and a radio success is not necessarily service continuity.

## Investigation model

1. Identify the actual procedure: connected handover, conditional execution, idle/inactive reselection, inter-system mobility or secondary-leg change. Do not mix their denominators.
2. Correlate time-aligned evidence across report generation/delivery, source decision, preparation, command, target synchronization/access, radio completion and applicable user-plane transition.
3. Separate failure trigger, recovery, and root-cause hypothesis. MRO early/late/wrong-cell patterns require linked failure/recovery identities and applicable context; short residence alone is not causal.
4. Evaluate competing coverage, radio, topology, admission, capability, signaling and measurement-quality explanations. If required telemetry is unavailable, retain unknown and abstain.
5. All proposed investigations are read-only and blocked from operational eligibility while draft. Any future change needs independent review, operator policy and field validation.

## Unit inventory

### Measurement and triggering

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [a3-offset](units/a3-offset.yaml) | Relative event configuration delays an otherwise viable candidate | 38.331, 38.215, 38.300 |
| [a5-threshold](units/a5-threshold.yaml) | Dual-threshold reporting excludes an otherwise suitable target | 38.331, 38.215 |
| [ttt-delay](units/ttt-delay.yaml) | Event persistence requirement exceeds usable transition time | 38.331, 38.133, 38.300 |
| [filter-lag](units/filter-lag.yaml) | Measurement filtering masks a rapid radio transition | 38.331, 38.215, 38.133 |
| [hysteresis-instability](units/hysteresis-instability.yaml) | Small event hysteresis permits repeated boundary crossings | 38.331, 38.215, 38.300 |
| [measurement-gap](units/measurement-gap.yaml) | Inter-frequency measurement opportunity is inadequate | 38.331, 38.133, 38.306 |
| [measurement-object](units/measurement-object.yaml) | Missing or incorrect measurement object suppresses a target | 38.331, 38.306, 38.300 |
| [quantity-mismatch](units/quantity-mismatch.yaml) | Inconsistent measurement quantity misrepresents the handover boundary | 38.331, 38.215, 38.133 |
| [report-delivery](units/report-delivery.yaml) | Measurement report generated but not delivered to decision point | 38.331, 38.321, 38.300 |
| [decision-delay](units/decision-delay.yaml) | Handover selection follows an eligible delivered report too late | 38.300, 38.331, 38.423 |

### Preparation and neighbor topology

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [neighbor-missing](units/neighbor-missing.yaml) | Eligible observed target lacks a usable directed neighbor relation | 38.300, 38.331, 38.423 |
| [neighbor-excluded](units/neighbor-excluded.yaml) | Existing neighbor is barred or filtered from selection | 38.300, 38.331, 38.423 |
| [identity-ambiguity](units/identity-ambiguity.yaml) | Neighbor identity ambiguity sends selection toward an incorrect cell | 38.300, 38.331, 38.423 |
| [xn-unavailable](units/xn-unavailable.yaml) | Unavailable Xn signaling path limits intended handover preparation | 38.423, 38.300, 23.502 |
| [xn-prep-reject](units/xn-prep-reject.yaml) | Xn handover preparation explicitly rejected | 38.423, 38.300 |
| [ng-prep-reject](units/ng-prep-reject.yaml) | NG-based handover preparation fails before radio execution | 38.413, 38.300, 23.502 |
| [target-admission](units/target-admission.yaml) | Target resource admission prevents prepared handover | 38.423, 38.413, 38.300 |
| [context-incompatibility](units/context-incompatibility.yaml) | Target UE context or capability is not supported | 38.423, 38.413, 38.306 |
| [preparation-timeout](units/preparation-timeout.yaml) | Preparation response takes longer than the available procedure budget | 38.423, 38.413, 38.300 |
| [relation-asymmetry](units/relation-asymmetry.yaml) | Directed neighbor behavior is asymmetric in a bidirectional corridor | 38.300, 38.331, 38.423 |

### Execution and continuity

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [source-command-loss](units/source-command-loss.yaml) | Prepared handover command fails to reach the UE | 38.331, 38.300, 38.423 |
| [target-sync-failure](units/target-sync-failure.yaml) | UE cannot acquire intended target synchronization | 38.331, 38.133, 38.321 |
| [target-rach-failure](units/target-rach-failure.yaml) | Target random access fails during handover execution | 38.321, 38.331, 38.133 |
| [rach-contention](units/rach-contention.yaml) | Contention or access-resource pressure affects mobility attempts | 38.321, 38.331, 38.300 |
| [target-ul-limited](units/target-ul-limited.yaml) | Target downlink is usable but uplink access is constrained | 38.321, 38.133, 38.331 |
| [t304-expiry](units/t304-expiry.yaml) | Mobility reconfiguration timer expires before completion | 38.331, 38.321, 38.133 |
| [completion-loss](units/completion-loss.yaml) | Target access succeeds but radio reconfiguration completion is not confirmed | 38.331, 38.300, 38.423 |
| [path-switch-failure](units/path-switch-failure.yaml) | Radio transition succeeds but user-plane path establishment fails | 38.413, 23.502, 38.300 |
| [forwarding-gap](units/forwarding-gap.yaml) | Mobility data-forwarding transition produces packet loss or reordering | 38.300, 38.423, 23.502 |
| [interruption-radio](units/interruption-radio.yaml) | Successful handover has excessive radio service interruption | 38.133, 38.300, 38.331 |

### MRO and radio link failure

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [late-handover](units/late-handover.yaml) | Failure before or during delayed mobility is consistent with too-late handover | 38.300, 38.331, 38.423 |
| [early-handover](units/early-handover.yaml) | Failure soon after transition with recovery on previous source is consistent with too-early handover | 38.300, 38.331, 38.423 |
| [wrong-target](units/wrong-target.yaml) | Failure after a target choice with recovery on a different cell supports wrong-cell handover hypothesis | 38.300, 38.331, 38.423 |
| [ping-pong](units/ping-pong.yaml) | Repeated bidirectional handovers with short residence indicate potential ping-pong | 38.300, 38.331, 28.552 |
| [dominance-oscillation](units/dominance-oscillation.yaml) | Time-varying relative cell quality destabilizes target suitability | 38.215, 38.331, 38.300 |
| [rlf-downlink](units/rlf-downlink.yaml) | Downlink radio-link monitoring failure precedes service loss | 38.331, 38.133, 38.300 |
| [rlf-ul-access](units/rlf-ul-access.yaml) | Random access or uplink signaling failure contributes to RLF | 38.331, 38.321, 38.300 |
| [rlf-beam](units/rlf-beam.yaml) | Beam recovery impairment precedes radio connection failure | 38.331, 38.321, 38.133 |
| [reestablishment-failure](units/reestablishment-failure.yaml) | Radio failure recovery cannot restore the connection | 38.331, 38.321, 38.300 |
| [rlf-no-viable-neighbor](units/rlf-no-viable-neighbor.yaml) | Radio link failure coincides with absent usable transition candidate | 38.331, 38.215, 38.300 |

### Idle, inter-RAT and advanced mobility

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [idle-reselection](units/idle-reselection.yaml) | Idle-mode reselection retains a less suitable cell | 38.304, 38.331, 38.306 |
| [idle-interfreq](units/idle-interfreq.yaml) | Inter-frequency idle reselection is constrained by search or priority criteria | 38.304, 38.331, 38.306 |
| [interfreq-execution](units/interfreq-execution.yaml) | Inter-frequency connected mobility fails despite candidate reporting | 38.331, 38.133, 38.306 |
| [interrat-measurement](units/interrat-measurement.yaml) | Inter-system candidate reporting is absent or late | 38.331, 38.133, 38.306 |
| [interrat-procedure](units/interrat-procedure.yaml) | NR to LTE mobility procedure fails despite eligible target | 38.300, 38.331, 23.502 |
| [capability-mismatch](units/capability-mismatch.yaml) | UE capability or supported band context limits candidate availability | 38.306, 38.331, 37.340 |
| [conditional-no-execution](units/conditional-no-execution.yaml) | Prepared conditional handover is not executed before source failure | 38.331, 38.300, 38.423 |
| [conditional-execution-failure](units/conditional-execution-failure.yaml) | Conditional handover condition is met but target execution fails | 38.331, 38.300, 38.423 |
| [scg-change-failure](units/scg-change-failure.yaml) | Secondary-node or PSCell mobility change fails without necessarily losing master connection | 37.340, 38.331, 38.423 |
| [scg-recovery](units/scg-recovery.yaml) | Repeated failure and recovery of secondary leg degrades continuity | 37.340, 38.331, 38.300 |

### Mobility context, load and evidence

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [fast-mobility](units/fast-mobility.yaml) | High-speed cohort has inadequate time margin for transitions | 38.133, 38.331, 38.300 |
| [corner-transition](units/corner-transition.yaml) | Abrupt street-corner propagation transition leaves little mobility margin | 38.215, 38.133, 38.331, 37.320 |
| [corridor-transition](units/corridor-transition.yaml) | Persistent directed transition weakness on mobility corridor | 38.300, 38.331, 37.320, 28.552 |
| [load-steering-rejected](units/load-steering-rejected.yaml) | Load-directed mobility fails due to target admission or suitability | 38.300, 38.423, 28.552 |
| [load-steering-ineffective](units/load-steering-ineffective.yaml) | Successful moves do not relieve source load or persist on target | 38.300, 28.552, 38.331 |
| [boundary-residual](units/boundary-residual.yaml) | Observed handover boundary differs from a comparable predicted boundary | 38.331, 38.215, 37.320 |
| [denominator-mismatch](units/denominator-mismatch.yaml) | Mobility KPI discrepancy arises from mismatched procedure denominator | 28.552, 38.300, 38.423 |
| [trace-censoring](units/trace-censoring.yaml) | Missing recovery or target trace creates ambiguous mobility diagnosis | 37.320, 38.331, 28.552 |
| [pair-concentration](units/pair-concentration.yaml) | A small set of directed pairs contributes disproportionate mobility failures | 28.552, 38.423, 38.300 |
| [mobility-regression](units/mobility-regression.yaml) | Mobility outcome degradation follows a documented configuration change | 38.300, 38.331, 28.552 |

## Try the synthetic fixtures

```sh
aiku validate knowledge/packs/nr-mobility
aiku search knowledge/packs/nr-mobility --observation knowledge/packs/nr-mobility/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-mobility --observation knowledge/packs/nr-mobility/example-observation.yaml --unit nr.mob.late-handover
```

The example and nine additional fixtures assert constructed flags; they exercise deterministic retrieval, tri-state assessment and blocker behavior, not field diagnostic accuracy. See [public research profile](../../../docs/public-research-packs.md).
