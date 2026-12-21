# Synthetic recipe: expected bidirectional voice, one-way delivery

**Recipe ID:** `synthetic.voice_direction_gap`, version 0.1.0.

**AIKU:** `ims.voice.media-one-way`, revision 0.11.0.

**Binding:** `synthetic.voice.direction`, version 0.1.0.

**Capability catalog:** `synthetic.telecom.data-capabilities`, version 0.1.0.

Illustrative OKF-style Markdown only. No actual OKF adapter, source connector,
query, playback, call generation, or live collection is implemented.

## Scope and acquisition

Use independently authorized, pseudonymized session and stream tokens, expected
direction, and a half-open time window. Verify actual IMS media branch, codec,
direction and applicable voice architecture. Never retrieve audio, packet payload,
raw SIP/SDP bodies, endpoint addresses, credentials or subscriber identifiers.

Resolve these reusable **primitive** contracts in the operator's governed registry:

1. `synthetic.sip_dialog_events`: verify relevant answered dialog/branch and
   applicable in-dialog state. A call answer alone does not prove usable audio.
2. `synthetic.media_negotiation`: establish expected actual media directions,
   codec and hold-state applicability; intended unidirectional media is not a
   network delivery failure.
3. `synthetic.bearer_inventory` and `synthetic.delivery_outcomes`: establish
   actual eligible voice path and unique directional delivery. The same contracts
   are reused by the secondary-leg traffic example.
4. `synthetic.rtp_receiver` and `synthetic.media_boundary`: match independently
   authorized, sufficiently complete receiver and boundary summaries to the same
   session/stream and observed interval. Separate generation, transfer, receipt,
   late discard and unknown coverage.

For `e2` (corroboration), the composite capability
`synthetic.correlate_voice_direction` proposes a scoped assertion about the
last verified affected boundary. For `e3` (discriminator),
`synthetic.discriminate_voice_direction` must separately exclude intended
one-way/hold state, verified suppression, early-media branch and missing evidence.
Do not interpret silence alone as transport failure or inspect call content.

Return the versioned normalized flag with source/snapshot references only if
independently established. 1 means support, 0 means refutation, omission means
unknown. No guarantee is implied by a catalog entry or shared dependency.
The harness owns scope authorization, actual query semantics, provenance,
time/identity alignment, evidence-quality checks and independent review.
