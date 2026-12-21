# NR SA, NSA, multi-connectivity and carrier aggregation (v0.10.0)

54 draft hypotheses across six groups, 166 composite evidence/control flags and 22 public references. No vendor counter names, device identifiers, executable network-change commands, or field validation.

## Investigation model

- Establish actual deployment and core architecture, then master/secondary node and cell-group role. EN-DC uses the LTE master and NR secondary context and applicable X2 procedures; other MR-DC variants can use different roles and protocols. Do not infer EN-DC from a 5G indicator. SA may have multiple component carriers; DC and CA are not mutually exclusive.
- Scope NR as the subject or a secondary leg. The existing technology selector is NR; the precise deployment variant, group, bearer, direction, release and feature applicability **must be established by evidence**. The engine does not enforce those free-text predicates or classify deployment mode from raw signaling.
- Distinguish candidate measurement, eligibility, initiation, preparation, UE configuration, required PSCell access and actual group use. Absence in a collected trace is unknown unless completeness is established.
- Distinguish MCG/SCell/SCG roles: PCell in MCG, PSCell in SCG, and applicable SCells within a group. Separate configured, activated, dormant, eligible, scheduled and delivered service; do not use SCG and SCell activation interchangeably.
- Validate actual capability combinations, feature sets, BWP, scheduling cell versus scheduled carrier and direction; individual-band support is insufficient. Verify user-plane topology independently of signaling relationships.
- Account per-leg resource-time, distinct protocol recovery and unique delivery, including PDCP duplication/reordering. Control-plane success does not establish service. Compare matched exposure and common-support cohorts, not nominal summed peak rates.
- Public editions document mechanisms only; no deployed configuration, causal classifier, vendor policy or optimization is inferred.

## Unit inventory


### Deployment mode, coverage and feature eligibility (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [mode-misclassification](units/mode-misclassification.yaml) | Reported 5G mode differs from actual connection architecture | 37.340, 38.300, 23.501 |
| [sa-selection-gap](units/sa-selection-gap.yaml) | NR SA selection or access does not occur despite apparent NR availability | 38.304, 38.331, 24.501, 23.501 |
| [sa-registration-gap](units/sa-registration-gap.yaml) | SA RRC establishment is not followed by successful 5GS registration | 38.331, 24.501, 23.502, 38.413 |
| [sa-session-gap](units/sa-session-gap.yaml) | SA registration is not followed by usable requested session resources | 23.501, 23.502, 24.501, 38.413 |
| [endc-eligibility](units/endc-eligibility.yaml) | An LTE master connection has no eligible EN-DC addition opportunity | 37.340, 36.331, 36.423, 38.306 |
| [capability-combination](units/capability-combination.yaml) | Required LTE-NR or NR-CA band combination is not supported by the actual UE | 37.340, 38.306, 38.331, 36.331 |
| [feature-set-limit](units/feature-set-limit.yaml) | Supported combination permits fewer carriers, layers or bandwidth than expected | 38.306, 38.214, 38.331 |
| [measurement-addition-gap](units/measurement-addition-gap.yaml) | Eligible secondary candidate measurement or report is unavailable | 37.340, 36.331, 38.331, 38.133 |
| [sa-nsa-cohort-mix](units/sa-nsa-cohort-mix.yaml) | SA versus NSA experience difference is confounded by cohort composition | 37.340, 23.501, 28.552, 38.306 |

### Secondary-node preparation and activation (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [addition-not-attempted](units/addition-not-attempted.yaml) | Qualified secondary-node candidate is not pursued | 37.340, 36.331, 38.331, 36.423 |
| [sn-prep-reject](units/sn-prep-reject.yaml) | Secondary node explicitly rejects resource preparation | 37.340, 36.423, 38.423 |
| [sn-prep-timeout](units/sn-prep-timeout.yaml) | Secondary-node preparation lacks confirmed response | 37.340, 36.423, 38.423 |
| [sn-ue-config-gap](units/sn-ue-config-gap.yaml) | Successful secondary preparation does not establish UE reconfiguration completion | 37.340, 36.331, 38.331, 36.423, 38.423 |
| [pscell-access-gap](units/pscell-access-gap.yaml) | Secondary group configuration is not followed by confirmed required PSCell access | 37.340, 38.331, 38.321, 38.213 |
| [sn-addition-latency](units/sn-addition-latency.yaml) | Secondary addition is successful but takes longer than qualified baseline | 37.340, 36.423, 38.423, 38.331 |
| [scg-activation-gap](units/scg-activation-gap.yaml) | Configured SCG does not enter expected active service state | 37.340, 38.331, 38.321 |
| [scg-active-no-data](units/scg-active-no-data.yaml) | Configured and active secondary group carries little useful data despite demand | 37.340, 38.321, 38.323, 28.552 |
| [inter-node-association](units/inter-node-association.yaml) | Shared inter-node signaling dependency interrupts secondary setup or maintenance | 37.340, 36.423, 38.423, 28.552 |

### Secondary cell group failure, mobility and recovery (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [scg-rlf](units/scg-rlf.yaml) | Applicable SCG radio-link failure is reported while master context may persist | 37.340, 36.331, 38.331, 38.133 |
| [scg-ra-failure](units/scg-ra-failure.yaml) | SCG random access problem is associated with failure handling | 38.321, 38.331, 36.331, 37.340 |
| [scg-rlc-exhaustion](units/scg-rlc-exhaustion.yaml) | SCG RLC AM maximum retransmission indication aligns with secondary failure | 38.322, 38.331, 36.331, 37.340 |
| [scg-config-failure](units/scg-config-failure.yaml) | UE reports a secondary configuration or reconfiguration failure | 37.340, 36.331, 38.331, 38.306 |
| [scg-intentional-release](units/scg-intentional-release.yaml) | Intentional secondary release or deactivation is miscounted as failure | 37.340, 36.331, 38.331, 28.552 |
| [scg-change-failure](units/scg-change-failure.yaml) | Secondary-node or PSCell change fails before stable target service | 37.340, 36.423, 38.423, 38.331 |
| [scg-churn](units/scg-churn.yaml) | Repeated secondary-group release and addition reduces useful occupancy | 37.340, 28.552, 38.331 |
| [mcg-failure-secondary-survives](units/mcg-failure-secondary-survives.yaml) | Master group impairment coexists with secondary group availability | 37.340, 38.331, 36.331 |
| [split-bearer-recovery](units/split-bearer-recovery.yaml) | Secondary impairment is followed by incomplete retained-bearer delivery recovery | 37.340, 38.323, 38.322, 38.331 |

### Carrier aggregation configuration and SCell lifecycle (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [ca-config-gap](units/ca-config-gap.yaml) | Eligible component carrier is not configured as an SCell | 38.331, 38.306, 38.300 |
| [ca-config-failure](units/ca-config-failure.yaml) | Attempted SCell configuration does not complete | 38.331, 38.306, 38.321 |
| [scell-activation-gap](units/scell-activation-gap.yaml) | Configured SCell does not enter expected activation state | 38.321, 38.331, 38.133, 38.213 |
| [scell-activation-latency](units/scell-activation-latency.yaml) | SCell activation takes longer than matched eligible baseline | 38.321, 38.133, 38.213, 38.331 |
| [ca-dormant-state](units/ca-dormant-state.yaml) | Dormant BWP or intentionally inactive SCell is mistaken for a fault | 38.321, 38.331, 38.213 |
| [scell-deactivation-churn](units/scell-deactivation-churn.yaml) | Repeated SCell activation/deactivation fragments eligible usage | 38.321, 38.331, 28.552 |
| [scell-active-no-grants](units/scell-active-no-grants.yaml) | An active eligible SCell receives few actual grants despite backlog | 38.321, 38.214, 38.213, 28.552 |
| [scell-granted-low-goodput](units/scell-granted-low-goodput.yaml) | SCell receives grants but contributes little unique useful delivery | 38.214, 38.321, 38.323, 28.552 |
| [ul-ca-eligibility](units/ul-ca-eligibility.yaml) | DL aggregation is present but expected UL aggregation is ineligible or unused | 38.306, 38.331, 38.214, 38.213 |

### Carrier scheduling, RF constraints and resource distribution (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [weak-secondary-rf](units/weak-secondary-rf.yaml) | Secondary cell or carrier has insufficient qualified RF performance | 38.215, 38.214, 38.133, 37.340 |
| [secondary-interference](units/secondary-interference.yaml) | Secondary-leg reliability deteriorates with independently verified interference | 38.215, 38.214, 38.211 |
| [anchor-control-bottleneck](units/anchor-control-bottleneck.yaml) | Master or primary control path limits otherwise available secondary service | 37.340, 38.213, 38.321, 38.331 |
| [cross-carrier-control](units/cross-carrier-control.yaml) | Cross-carrier scheduling association is misinterpreted or impaired | 38.331, 38.213, 38.214, 38.321 |
| [ul-shared-power](units/ul-shared-power.yaml) | Simultaneous UL legs or carriers face a qualified shared UE power constraint | 38.213, 38.214, 38.306, 37.340 |
| [ca-rank-bandwidth](units/ca-rank-bandwidth.yaml) | Aggregated carrier throughput falls short of assumed bandwidth/layer capacity | 38.306, 38.214, 38.331, 28.552 |
| [secondary-scheduler-gap](units/secondary-scheduler-gap.yaml) | Eligible demand receives uneven service across primary and secondary resources | 37.340, 38.321, 38.214, 28.552 |
| [ca-utilization-mix](units/ca-utilization-mix.yaml) | Aggregate CA utilization is distorted by configured versus active exposure | 38.321, 38.331, 28.552 |
| [cohort-device-outlier](units/cohort-device-outlier.yaml) | A device or software cohort exhibits disproportionate CA or MR-DC impairment | 38.306, 37.340, 28.552 |

### Bearer routing, inter-node user plane and service experience (9)

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [split-bearer-routing](units/split-bearer-routing.yaml) | Split or secondary bearer is not sending expected eligible traffic over secondary leg | 37.340, 38.323, 38.331 |
| [bearer-placement-mismatch](units/bearer-placement-mismatch.yaml) | Service bearer placement differs from assumed MCG/SCG/split topology | 37.340, 38.323, 38.331, 36.331 |
| [inter-node-userplane-gap](units/inter-node-userplane-gap.yaml) | Inter-node user-plane impairment limits secondary bearer delivery | 37.340, 38.425, 28.552 |
| [bearer-path-delay](units/bearer-path-delay.yaml) | Leg-specific delivery path adds latency relative to matched service context | 37.340, 38.425, 38.323, 28.552 |
| [pdcp-reorder-leg](units/pdcp-reorder-leg.yaml) | Differential leg arrival delays increase PDCP reordering wait | 37.340, 38.323, 38.322 |
| [duplication-accounting](units/duplication-accounting.yaml) | Intentional duplicated bearer transmission inflates aggregate leg payload | 37.340, 38.323, 38.322 |
| [leg-traffic-attribution](units/leg-traffic-attribution.yaml) | SA/NSA or carrier contribution metric cannot be reconciled with actual payload path | 37.340, 38.321, 38.323, 28.552 |
| [mode-transition-interruption](units/mode-transition-interruption.yaml) | SA/NSA or inter-system transition coincides with incomplete service continuity | 23.501, 23.502, 37.340, 38.331 |
| [ca-experience-delta](units/ca-experience-delta.yaml) | CA or dual-connectivity use has lower-than-expected measured service benefit | 37.340, 38.306, 38.214, 28.552 |

## Try the synthetic fixtures

```sh
aiku validate knowledge/packs/nr-multiconnectivity
aiku search knowledge/packs/nr-multiconnectivity --observation knowledge/packs/nr-multiconnectivity/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-multiconnectivity --observation knowledge/packs/nr-multiconnectivity/example-observation.yaml --unit nr.mc.scg-active-no-data
```

The example and eighteen additional synthetic fixtures exercise contract behavior, not diagnostic accuracy. See the [public research profile](../../../docs/public-research-packs.md) and the [evidence-binding recipe design](../../../docs/evidence-bindings.md).
