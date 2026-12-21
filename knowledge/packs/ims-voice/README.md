# IMS voice accessibility, VoLTE, VoNR and audio quality (v0.11.0)

54 draft investigations, 166 composite evidence/control flags, 27 public mechanism references. LTE/EPS and NR/5GS access are scoped at pack and unit level; shared IMS and media mechanisms are applicable to either only in a verified voice context. No production classifier or automatic actions.

## Investigation model

- Verify actual voice mode, IMS connectivity, initial/refresh registration, SIP transaction and actual dialog. Normal challenge, busy/decline, user cancellation or missing observation is not automatically network failure.
- Separate EPS dedicated bearer/E-RAB from 5GS QoS flow/DRB. Establish actual media mapping and applied policy; a configured QCI or 5QI label alone cannot identify voice-path delivery. Voice over NR, EPS fallback for setup and supported SRVCC for existing call continuity are different. Free-text architecture, procedure, service and release conditions must be established by evidence; technology selector alone is insufficient.
- Independently confirm bidirectional expected audio and actual media generation, path, receiver outcome and playout. No collection of actual audio, packet payload, credentials, keys, raw signaling bodies or subscriber identifiers. Use authorized sanitized outcome metadata only. Do not make live calls, collect content, or disrupt service. Emergency-service test or diagnosis is outside scope.
- Separate RTP interarrival jitter, loss/late discard, one-way delay, codec negotiation, actual codec mode and estimated quality. Handle stream identity, counter semantics, silence suppression, duplication, source clocks and censored observations. RTCP round-trip and jitter are not one-way delay; a modeled score is not a subjective listening test.
- Distinguish radio failure, bearer/path interruption, dialog ending and verified service impact. Match cohort and exposure; abstain when synchronized metadata is insufficient. Do not prescribe vendor values, default thresholds, retry settings or codec parameters.

## Unit inventory


### IMS availability and registration (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [voice-mode-mismatch](units/voice-mode-mismatch.yaml) | LTE / NR | Displayed voice capability differs from verified voice access and IMS state | 23.228, 23.401, 23.501, 23.502 |
| [ims-entitlement](units/ims-entitlement.yaml) | LTE / NR | IMS voice service is not eligible in the actual subscription or access context | 23.228, 23.401, 23.501, 24.229 |
| [ims-access-bearer-gap](units/ims-access-bearer-gap.yaml) | LTE / NR | IMS signaling connectivity is not usable after access registration | 23.401, 23.501, 23.502, 23.228 |
| [pcscf-discovery-gap](units/pcscf-discovery-gap.yaml) | LTE / NR | Applicable P-CSCF discovery or reachability is incomplete | 23.228, 24.229, 23.401, 23.501 |
| [ims-registration-gap](units/ims-registration-gap.yaml) | LTE / NR | Initial SIP REGISTER transaction lacks confirmed completion | 23.228, 24.229, RFC3261 |
| [ims-auth-incomplete](units/ims-auth-incomplete.yaml) | LTE / NR | IMS authentication or security procedure does not complete | 23.228, 24.229, RFC3261 |
| [ims-registration-reject](units/ims-registration-reject.yaml) | LTE / NR | Explicit final IMS registration rejection affects eligible service | 23.228, 24.229, RFC3261 |
| [ims-reregistration-loss](units/ims-reregistration-loss.yaml) | LTE / NR | Established IMS registration is later lost or refresh remains incomplete | 23.228, 24.229, RFC3261 |
| [ims-signaling-transport](units/ims-signaling-transport.yaml) | LTE / NR | IMS signaling exchange is impaired at a verified connectivity boundary | 23.228, 24.229, RFC3261 |

### Call establishment and SIP dialog progression (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [invite-not-delivered](units/invite-not-delivered.yaml) | LTE / NR | An initiated voice INVITE does not reach a verified downstream signaling boundary | 24.229, 23.228, RFC3261 |
| [invite-final-reject](units/invite-final-reject.yaml) | LTE / NR | Explicit unsuccessful SIP final response ends an eligible voice setup attempt | 24.229, 23.228, RFC3261 |
| [invite-transaction-timeout](units/invite-transaction-timeout.yaml) | LTE / NR | Voice setup transaction does not reach a known final outcome | 24.229, RFC3261, 23.228 |
| [terminating-reachability](units/terminating-reachability.yaml) | LTE / NR | Terminating IMS contact or access reachability constrains incoming call | 23.228, 24.229, 23.401, 23.502 |
| [provisional-progress-delay](units/provisional-progress-delay.yaml) | LTE / NR | Voice setup latency is concentrated before provisional progress | 24.229, RFC3261, 23.228 |
| [precondition-stall](units/precondition-stall.yaml) | LTE / NR | Applicable media resource preconditions remain unresolved during setup | 24.229, 26.114, 23.203, 23.501 |
| [dialog-ack-gap](units/dialog-ack-gap.yaml) | LTE / NR | Successful INVITE response is not followed by corroborated applicable ACK/dialog progression | 24.229, RFC3261 |
| [caller-cancel](units/caller-cancel.yaml) | LTE / NR | Caller cancellation or declined/no-answer outcome is mistaken for a network setup failure | RFC3261, 24.229, 23.228 |
| [codec-negotiation-gap](units/codec-negotiation-gap.yaml) | LTE / NR | Voice call offer/answer fails to establish compatible media parameters | 24.229, 26.114, RFC3264 |

### Voice resource establishment and QoS delivery (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [volte-bearer-setup-gap](units/volte-bearer-setup-gap.yaml) | LTE | VoLTE media bearer setup does not complete in the applicable EPS context | 23.401, 23.203, 24.301, 36.413, 36.331 |
| [vonr-flow-setup-gap](units/vonr-flow-setup-gap.yaml) | NR | VoNR media QoS flow or associated radio bearer establishment is incomplete | 23.501, 23.502, 24.501, 38.413, 38.331 |
| [voice-qos-mapping](units/voice-qos-mapping.yaml) | LTE / NR | Voice media traffic is not confirmed on the intended bearer or QoS flow | 23.203, 23.401, 23.501, 23.502, 26.114 |
| [voice-admission-limit](units/voice-admission-limit.yaml) | LTE / NR | Requested voice resources are explicitly refused in an applicable admission context | 23.203, 23.501, 36.413, 38.413 |
| [voice-scheduler-delay](units/voice-scheduler-delay.yaml) | LTE / NR | Voice radio service misses timely eligible scheduling opportunities under active demand | 23.203, 23.501, 36.331, 38.331, 26.114 |
| [voice-repeat-delay](units/voice-repeat-delay.yaml) | LTE / NR | Radio recovery or repeated delivery attempts coincide with late voice packet delivery | 36.331, 36.321, 36.322, 38.331, 38.321, 38.322, 26.114, RFC3550 |
| [volte-bearer-release](units/volte-bearer-release.yaml) | LTE | Established VoLTE media bearer is unexpectedly released | 23.401, 24.301, 36.413, 36.331 |
| [vonr-flow-release](units/vonr-flow-release.yaml) | NR | Established VoNR media QoS flow or DRB path is unexpectedly lost | 23.501, 23.502, 24.501, 38.413, 38.331 |
| [voice-policy-profile](units/voice-policy-profile.yaml) | LTE / NR | Applied media resource policy differs from the expected eligible voice service profile | 23.203, 23.401, 23.501, 26.114 |

### RTP media delivery, buffering and codec (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [media-no-flow](units/media-no-flow.yaml) | LTE / NR | Answered call has no confirmed usable audio media flow | 26.114, 24.229, RFC3550, RFC3264 |
| [media-one-way](units/media-one-way.yaml) | LTE / NR | One expected audio direction is not delivered while the opposite direction works | 26.114, RFC3550, RFC3264 |
| [media-direction-mismatch](units/media-direction-mismatch.yaml) | LTE / NR | Negotiated media direction or hold state explains apparent missing audio | RFC3264, 24.229, 26.114 |
| [rtp-loss-burst](units/rtp-loss-burst.yaml) | LTE / NR | Burst RTP loss affects voice continuity more than headline mean loss suggests | RFC3550, RFC3611, 26.114 |
| [rtp-jitter-rise](units/rtp-jitter-rise.yaml) | LTE / NR | Receiver RTP interarrival jitter rises in matched voice stream context | RFC3550, 26.114, RFC3611 |
| [jitter-buffer-discard](units/jitter-buffer-discard.yaml) | LTE / NR | Voice packets arrive but miss playout or are discarded by jitter-buffer behavior | 26.114, RFC3611, RFC3550 |
| [codec-downgrade](units/codec-downgrade.yaml) | LTE / NR | Negotiated or actual voice codec mode is less favorable than qualified baseline | 26.114, RFC3264, 24.229 |
| [transcoding-impact](units/transcoding-impact.yaml) | LTE / NR | Verified media interworking or transcoding contributes to observed quality/latency difference | 26.114, 23.228, 24.229 |
| [rtp-counter-artifact](units/rtp-counter-artifact.yaml) | LTE / NR | RTP loss or packet count appears abnormal due to stream/accounting differences | RFC3550, RFC3611, 26.114 |

### Radio continuity, mobility and call retainability (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [voice-radio-rf](units/voice-radio-rf.yaml) | LTE / NR | Voice media degradation aligns with verified direction-specific radio impairment | 36.331, 38.331, 38.215, 26.114 |
| [voice-rlf-drop](units/voice-rlf-drop.yaml) | LTE / NR | Verified radio link failure precedes interrupted active voice service | 36.331, 38.331, 23.401, 23.501, 26.114 |
| [voice-ho-interruption](units/voice-ho-interruption.yaml) | LTE / NR | Voice media interruption is associated with a verified connected mobility event | 36.331, 38.331, 23.401, 23.502, 26.114 |
| [voice-path-switch-gap](units/voice-path-switch-gap.yaml) | LTE / NR | Successful handover is not followed by verified usable voice user-plane path | 23.401, 23.502, 36.413, 38.413, 26.114 |
| [eps-fallback-required](units/eps-fallback-required.yaml) | NR | Voice attempt requires applicable EPS fallback rather than direct VoNR | 23.501, 23.502, 24.501, 23.401 |
| [eps-fallback-failure](units/eps-fallback-failure.yaml) | NR | Qualified EPS fallback attempt does not establish expected eligible LTE voice service | 23.502, 23.401, 24.501, 24.301, 24.229 |
| [srvcc-continuity-gap](units/srvcc-continuity-gap.yaml) | LTE | Applicable SRVCC transfer fails to preserve an established voice call | 23.216, 23.401, 36.331, 23.228 |
| [sip-midcall-modification](units/sip-midcall-modification.yaml) | LTE / NR | Mid-call SIP/SDP session modification coincides with media disruption | 24.229, RFC3261, RFC3264, 26.114 |
| [dialog-abnormal-end](units/dialog-abnormal-end.yaml) | LTE / NR | Established voice call ends unexpectedly with independently qualified service impact | 24.229, RFC3261, 23.228, 28.552 |

### End-to-end audio quality, measurement and cohorts (9)

| AIKU | Access scope | Engineering hypothesis | Public mechanisms |
|---|---|---|---|
| [media-path-loss](units/media-path-loss.yaml) | LTE / NR | Qualified voice media loss is localized to a verified nonradio path boundary | RFC3550, 26.114, 23.228 |
| [voice-path-delay](units/voice-path-delay.yaml) | LTE / NR | End-to-end voice media delay increases along verified path stages | 26.114, RFC3550, RFC3611 |
| [mos-model-bias](units/mos-model-bias.yaml) | LTE / NR | Estimated voice quality score changes with model inputs or applicability rather than verified listening experience | G.107, 26.114, RFC3611 |
| [voice-quality-denominator](units/voice-quality-denominator.yaml) | LTE / NR | Reported poor-voice fraction or drop rate is biased by inconsistent exposure definitions | 28.552, 32.425, RFC3550, RFC3611 |
| [setup-delay-mix](units/setup-delay-mix.yaml) | LTE / NR | Aggregate call setup delay shifts because procedure or outcome mix changes | 24.229, RFC3261, 23.502, 28.552 |
| [voice-device-cohort](units/voice-device-cohort.yaml) | LTE / NR | Voice quality or accessibility disparity persists within a matched device/software cohort | 26.114, 38.306, 28.552, 32.425 |
| [voice-temporal-cluster](units/voice-temporal-cluster.yaml) | LTE / NR | Recurring poor voice quality or drop episodes persist across qualified matched observation windows | 28.552, 32.425, 26.114, RFC3611 |
| [voice-silence-dtx](units/voice-silence-dtx.yaml) | LTE / NR | Intentional silence suppression or muted media is mistaken for packet loss or dead air | 26.114, RFC3550, RFC3264 |
| [voice-cross-domain-ambiguity](units/voice-cross-domain-ambiguity.yaml) | LTE / NR | Insufficient synchronized evidence prevents confident attribution of voice impairment | 23.228, 26.114, 28.552, RFC3550 |

## Run synthetic fixtures

```sh
aiku validate knowledge/packs/ims-voice
aiku search knowledge/packs/ims-voice --observation knowledge/packs/ims-voice/example-observation.yaml --top-k 5
aiku assess knowledge/packs/ims-voice --observation knowledge/packs/ims-voice/example-observation.yaml --unit ims.voice.media-one-way
```

The example and 18 additional cases test conformance, not diagnostic accuracy. See the [research profile](../../../docs/public-research-packs.md).
