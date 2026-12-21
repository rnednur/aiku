# NR/5GS accessibility, retainability and chronic fault research pack (v0.8.0)

62 draft hypotheses across six mechanism groups. Each contains three case-specific composite evidence requests, a shared symptom, three competing hypotheses, public mechanism provenance, a read-only investigation and validation criterion. The 190 flag definitions include the shared symptom and three research controls.

NR/5GS scope is explicit. The pack does not implement LTE/EPC or IMS diagnosis, a raw trace parser, fault correlation engine, anomaly detector, cause classifier, or safe parameter optimizer. Actual procedure version, UE state, actual split architecture, eligibility, trace completeness, and scope must be verified. Public references anchor protocol and measurement context, not the authored diagnosis. Evidence should use authorized non-secret, appropriately pseudonymized metadata only; never expose actual subscribers, keys, credentials or proprietary logs.

## Investigation model

1. Distinguish access restriction or deferral from initiated random access. Separate two-step and four-step progression, RRC establishment vs resume, explicit rejection vs timeout and successful fallback.
2. Distinguish RRC completion, NAS registration, paging/service request, session acceptance, per-session resources, QoS flow and DRB outcome, and actual user-plane delivery. A successful stage does not prove every downstream stage succeeded.
3. Separate intentional releases and state transitions from unexpected active service loss. Verify actual split RAN and shared signaling dependencies rather than assume physical topology.
4. Reconstruct genuine alarm episodes without confusing duplicates or acknowledgement changes with state oscillation. Verify alarm collection before claiming silent degradation and compare independent service evidence before claiming recovery.
5. Match exposure and procedure denominators, qualifying cohorts and matched time windows. A change or correlation is not causal proof. Unknown evidence remains unknown; no network change is authorized.

## Unit inventory

### Initial access and RRC establishment

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [cell-barred](units/cell-barred.yaml) | Cell access restriction prevents eligible UE access | 38.304, 38.331, 24.501 |
| [uac-deferral](units/uac-deferral.yaml) | Unified access control defers an eligible access attempt | 38.331, 24.501, 38.304 |
| [system-information-gap](units/system-information-gap.yaml) | UE cannot obtain required system information for access | 38.331, 38.211, 38.304 |
| [preamble-undetected](units/preamble-undetected.yaml) | Initial-access preamble lacks corroborated target detection | 38.321, 38.213, 38.331 |
| [response-undelivered](units/response-undelivered.yaml) | Detected four-step access preamble lacks successful RAR reception | 38.321, 38.213, 38.331 |
| [msg3-incomplete](units/msg3-incomplete.yaml) | Four-step access does not progress through expected Msg3 delivery | 38.321, 38.213, 38.331 |
| [contention-unresolved](units/contention-unresolved.yaml) | Four-step contention resolution does not complete | 38.321, 38.331, 38.213 |
| [two-step-incomplete](units/two-step-incomplete.yaml) | Two-step access fails at MsgA or MsgB rather than four-step stages | 38.321, 38.331, 38.213 |
| [rrc-request-unseen](units/rrc-request-unseen.yaml) | Initial RRC request is not decoded at the network | 38.331, 38.321, 38.473 |
| [rrc-reject](units/rrc-reject.yaml) | Explicit RRCReject prevents establishment or resume | 38.331, 38.300, 28.552 |

### RRC context, paging and control-plane reachability

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [rrc-setup-undelivered](units/rrc-setup-undelivered.yaml) | Network sends RRCSetup but UE receipt is not confirmed | 38.331, 38.321, 38.300 |
| [rrc-complete-missing](units/rrc-complete-missing.yaml) | UE receives RRCSetup but completion is not confirmed | 38.331, 38.321, 38.473 |
| [rrc-setup-timeout](units/rrc-setup-timeout.yaml) | T300 expiry indicates incomplete applicable RRC establishment | 38.331, 38.321, 28.552 |
| [resume-reject](units/resume-reject.yaml) | Explicit RRC rejection during inactive-state resume | 38.331, 38.300, 38.473 |
| [resume-timeout](units/resume-timeout.yaml) | Applicable T319 expiry indicates unsuccessful resume progression | 38.331, 38.300, 38.423 |
| [resume-fallback](units/resume-fallback.yaml) | Inactive resume falls back to setup because context or applicability differs | 38.331, 38.300, 38.423 |
| [idle-paging-gap](units/idle-paging-gap.yaml) | Idle UE misses a relevant core-originated paging opportunity | 38.413, 38.331, 38.304, 24.501 |
| [inactive-paging-gap](units/inactive-paging-gap.yaml) | RAN paging for inactive UE does not yield expected resume | 38.300, 38.331, 38.423 |
| [as-security-failure](units/as-security-failure.yaml) | Access-stratum security procedure does not complete | 38.331, 33.501, 38.413 |
| [f1-context-failure](units/f1-context-failure.yaml) | Split gNB UE context setup fails at F1 boundary | 38.473, 38.401, 38.331 |

### 5GS registration and NAS service access

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [nas-delivery-gap](units/nas-delivery-gap.yaml) | Completed RRC access does not establish confirmed initial NAS delivery | 38.413, 38.331, 24.501 |
| [identity-procedure-gap](units/identity-procedure-gap.yaml) | Applicable NAS identity procedure does not complete | 24.501, 23.502, 33.501 |
| [authentication-reject](units/authentication-reject.yaml) | 5GS authentication explicitly fails during eligible registration | 24.501, 33.501, 23.502 |
| [authentication-timeout](units/authentication-timeout.yaml) | Authentication transaction does not complete within applicable procedure context | 24.501, 33.501, 23.502 |
| [nas-security-failure](units/nas-security-failure.yaml) | NAS security activation fails after required authentication context | 24.501, 33.501, 23.502 |
| [registration-reject](units/registration-reject.yaml) | Explicit 5GS registration rejection identifies core-side decision outcome | 24.501, 23.502, 23.501 |
| [registration-no-accept](units/registration-no-accept.yaml) | Registration request reaches core without confirmed accept or reject | 24.501, 23.502, 38.413 |
| [registration-area-restriction](units/registration-area-restriction.yaml) | Allowed area or network-selection eligibility constrains registration | 24.501, 23.501, 23.502 |
| [nas-backoff](units/nas-backoff.yaml) | Applicable NAS retry/back-off context suppresses new attempts after rejection | 24.501, 23.502, 38.331 |
| [service-request-reject](units/service-request-reject.yaml) | Registered UE service restoration is rejected or incomplete | 24.501, 23.502, 38.413 |

### Session, QoS and bearer establishment

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [session-eligibility](units/session-eligibility.yaml) | Requested DNN or slice is not eligible for PDU session establishment | 24.501, 23.501, 23.502 |
| [pdu-session-reject](units/pdu-session-reject.yaml) | Explicit PDU session establishment rejection precedes usable user plane | 24.501, 23.502, 23.501 |
| [pdu-response-missing](units/pdu-response-missing.yaml) | Core receives PDU session request but final UE outcome is incomplete | 23.502, 24.501, 38.413 |
| [core-transaction-delay](units/core-transaction-delay.yaml) | Core network-function transaction delay limits access or session establishment | 23.502, 23.501, 24.501 |
| [initial-context-failure](units/initial-context-failure.yaml) | NGAP initial UE context setup is unsuccessful | 38.413, 38.331, 38.401 |
| [pdu-resource-failure](units/pdu-resource-failure.yaml) | NGAP PDU session resource setup fails for a requested session | 38.413, 23.502, 38.401 |
| [qos-partial-failure](units/qos-partial-failure.yaml) | Some requested QoS flows fail while PDU session resources otherwise succeed | 38.413, 23.501, 38.331 |
| [e1-bearer-failure](units/e1-bearer-failure.yaml) | CU-CP to CU-UP bearer context setup is unsuccessful | 38.463, 38.401, 38.413 |
| [drb-config-failure](units/drb-config-failure.yaml) | RRC data-radio-bearer reconfiguration does not complete | 38.331, 38.413, 38.473 |
| [userplane-unreachable](units/userplane-unreachable.yaml) | Signaling success is not followed by usable bidirectional user plane | 23.502, 23.501, 38.401, 38.413 |

### Retainability and shared signaling failures

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [intentional-release](units/intentional-release.yaml) | Normal inactivity or intended state transition is mistaken for a service drop | 38.331, 38.413, 24.501 |
| [abnormal-ue-release](units/abnormal-ue-release.yaml) | Unexpected UE context release interrupts active eligible service | 38.413, 38.331, 28.552 |
| [abnormal-session-release](units/abnormal-session-release.yaml) | An active PDU session is unexpectedly released before intended completion | 24.501, 23.502, 38.413 |
| [radio-delivery-exhaustion](units/radio-delivery-exhaustion.yaml) | Applicable RLC AM maximum retransmission indication precedes connection impairment | 38.322, 38.331, 38.321 |
| [rrc-recovery-failure](units/rrc-recovery-failure.yaml) | Connection recovery after radio failure does not restore eligible service | 38.331, 38.300, 38.413 |
| [ng-association-gap](units/ng-association-gap.yaml) | NG signaling association or reset affects multiple eligible contexts | 38.413, 38.401, 23.502 |
| [f1-association-loss](units/f1-association-loss.yaml) | Shared F1 control or user-plane dependency disruption affects served cells or contexts | 38.473, 38.401, 38.300 |
| [e1-association-loss](units/e1-association-loss.yaml) | E1 dependency disruption affects shared bearer contexts | 38.463, 38.401, 38.413 |
| [recurrent-bearer-recovery](units/recurrent-bearer-recovery.yaml) | Repeated bearer loss and restoration reduces service continuity | 38.413, 38.331, 28.552 |
| [release-denominator](units/release-denominator.yaml) | Release KPI changes with numerator or eligible exposure semantics | 28.552, 38.413, 38.331 |

### Chronic faults, outages and evidence

| AIKU | Engineering hypothesis | Public mechanism references |
|---|---|---|
| [cell-service-loss](units/cell-service-loss.yaml) | Verified cell service loss differs from absent PM or low traffic | 28.552, 28.111, 38.300 |
| [partial-site-loss](units/partial-site-loss.yaml) | A subset of site sectors or carriers is unavailable while others remain usable | 28.111, 28.552, 38.300 |
| [shared-dependency-failure](units/shared-dependency-failure.yaml) | Correlated impairments align with a verified common dependency | 38.401, 28.111, 28.552 |
| [alarm-heavy-service](units/alarm-heavy-service.yaml) | Repeated distinct alarms coincide with independently verified service impairment | 28.111, 28.552, 38.300 |
| [alarm-flapping](units/alarm-flapping.yaml) | Repeated genuine alarm state transitions correspond to recurring impairment | 28.111, 28.552 |
| [alarm-artifact](units/alarm-artifact.yaml) | Notification duplication or lifecycle semantics mimic alarm flapping | 28.111, 28.552 |
| [silent-degradation](units/silent-degradation.yaml) | Sustained qualified service deterioration lacks corresponding actionable alarm | 28.552, 28.111, 38.300 |
| [chronic-degradation](units/chronic-degradation.yaml) | Repeated or persistent degradation survives matched-cohort baseline comparison | 28.552, 28.111, 37.320 |
| [intermittent-fault](units/intermittent-fault.yaml) | Recurring intermittent service impairment is corroborated by state or boundary evidence | 28.111, 28.552, 37.320 |
| [recovery-not-restored](units/recovery-not-restored.yaml) | Cleared alarm or restored connectivity precedes incomplete service recovery | 28.111, 28.552, 38.300 |
| [regression-change](units/regression-change.yaml) | Reliability deterioration follows relevant documented configuration change | 28.552, 28.111, 38.331 |
| [trace-censoring](units/trace-censoring.yaml) | Collection gaps bias accessibility, outage or recovery classification | 37.320, 28.552, 28.111 |

## Try the synthetic fixtures

```sh
aiku validate knowledge/packs/nr-reliability
aiku search knowledge/packs/nr-reliability --observation knowledge/packs/nr-reliability/example-observation.yaml --top-k 5
aiku assess knowledge/packs/nr-reliability --observation knowledge/packs/nr-reliability/example-observation.yaml --unit nr.rel.rrc-setup-timeout
```

The example and thirteen additional fixtures exercise synthetic conformance, not field diagnostic accuracy. See [public research profile](../../../docs/public-research-packs.md).
