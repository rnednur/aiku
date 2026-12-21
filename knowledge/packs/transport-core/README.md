# Public transport, core and service-path research pack (v0.13.0)

66 draft AIKUs, 202 operator-derived evidence/control flags, 39 pinned public
technical references and 32 synthetic examples. These are authored engineering
hypotheses, not standardized troubleshooting rules or independently reviewed
diagnoses. LTE/NR selectors are coarse filters: verify actual EPC/5GC,
O-RAN/other split, logical/physical transport and applicable release separately.

| Area | Units |
|---|---:|
| Fronthaul, midhaul and physical transport | 10 |
| Transport utilization, queueing, loss and service class | 10 |
| Routing, OAM and measurement integrity | 10 |
| GTP-U and session user-plane path | 10 |
| Core control, user-plane processing and service dependencies | 10 |
| Slice, cross-domain attribution and accounting | 10 |
| Core and external-service boundary specificity | 6 |

## Engineering boundaries

- Treat O-RAN split 7-2x timing/reception windows only as applicable to the
  actual configured profile. Distinguish physical errors, link/service
  continuity, time/phase/frequency synchronization and radio processing.
  F1-U flow control is not proof of midhaul packet transport loss.
- Separate effective interface/link service, actual queueing and qualified
  loss, policing/shaping, class treatment, ECMP/bundle members and measurement
  artifacts. Never equate nominal utilization or alarms to service impairment.
- TWAMP/STAMP and Ethernet OAM describe their configured measurement scope.
  Existing probe results can support investigation only when endpoints, path,
  direction, class, clocks and exposure are qualified. No active probe is sent.
- GTP-U identifiers are endpoint-scoped. Match actual session, receiving
  endpoint and effective tunnel lifecycle through time. Distinguish Echo,
  Error Indication, End Marker where applicable, path switch, unique service
  delivery and unresolved capture. N3/N9 and S1-U/S5/S8 require actual paths.
- PFCP association, session operation, applied PDR/FAR/QER state and useful
  UPF forwarding are separate. Measure local ingress/egress under verified
  eligibility before attributing an impairment to a UPF; do not infer cause
  from CPU or a signaling success alone.
- Requested/allowed/selected slice, actual session membership, shared resource
  dependency and approved policy are separate. Slice KPIs need actual scope,
  eligible population and denominators. A slice identifier is not proof of
  dedicated resources.
- DNS negative responses, genuine timeout, cache cohort and gateway response
  categories require independent service observations. Do not attribute
  external application failure from a mobile-core boundary alone.
- Match session to path with effective-time, direction, boundary roles and
  known coverage. Distinguish radio, physical transport, midhaul, core and
  external segments; explicitly retain concurrent contributions, unresolved
  overlap and unknown service impact. Do not sum overlapping loss outcomes
  or independently computed percentiles.
- All observations in the examples are synthetic. Required flags are
  independently established assertions; missing, stale, ambiguous or
  unsupported remains unknown. No payload, addresses, real identifiers,
  raw signaling, active probes, network modifications or connector execution.

## Try it

```sh
aiku validate knowledge/packs/transport-core
aiku search knowledge/packs/transport-core --observation knowledge/packs/transport-core/example-observation.yaml --top-k 5
aiku assess knowledge/packs/transport-core --observation knowledge/packs/transport-core/example-observation.yaml --unit net.path.transport-boundary-loss
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/transport-boundary-loss-incomplete.yaml --unit net.path.transport-boundary-loss --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku evidence-plan knowledge/packs/transport-core --observation examples/evidence-bindings/upf-forwarding-gap-incomplete.yaml --unit net.path.upf-forwarding-gap --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```

See the [transport-boundary recipe](../../../examples/recipes/transport-boundary-loss.md)
and [UPF forwarding recipe](../../../examples/recipes/upf-forwarding-gap.md).
These bindings request evidence, not raw-record queries or validation of field accuracy.
