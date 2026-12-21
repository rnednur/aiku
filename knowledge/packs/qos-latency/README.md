# Public QoS and latency research pack (v0.12.0)

54 draft AIKUs, 166 operator-derived evidence/control flags, 32 pinned public
technical references and 19 synthetic examples. These are authored engineering
hypotheses, not standardized troubleshooting rules or independently reviewed
diagnoses. Technology selectors are only coarse filters; establish the actual
LTE/EPS, NR/5GS or interworking architecture and applicable release independently.

| Area | Units |
|---|---:|
| QoS classification, identity and bearer mapping | 9 |
| Admission, resource type and enforcement | 9 |
| Scheduling, queueing and radio service | 9 |
| Bearer/flow lifecycle and packet delivery | 9 |
| Latency budget, transport and core boundaries | 9 |
| Service classes, comparison and evidence accounting | 9 |

## Engineering boundaries

- QCI and 5QI are distinct class namespaces. QFI is scoped to a PDU session,
  and radio bearers can aggregate QoS flows. Standardized characteristics and
  actual configured/signaled profiles must not be confused. For locally used
  5QI values such as 132/133, determine resource type, target characteristics
  and effective mapping from authorized operator evidence; the public pack
  does not assign operator semantics.
- Distinguish GBR admission, eligible offered traffic, GFBR/GBR, maximum and
  aggregate caps, ARP admission/preemption versus packet scheduling priority,
  averaging windows and delay-critical burst conditions. Do not infer a
  guarantee from a numeric label or traffic starvation from an idle flow.
- In the referenced LTE/EPS architecture the QCI PDB scope is UE–PCEF;
  in the relevant 5GS architecture the 5QI PDB scope is UE–UPF terminating N6.
  Confirm the applicable release and endpoints. A radio subpath, RTT or
  application end-to-end latency is not the same measure. Interpret PDB/PER
  against the effective resource type, traffic conformance and applicable
  exceptions, including delay-critical GBR handling.
- Keep loss, delay, late arrival, reordering, duplication and unresolved
  coverage distinct. Verify time alignment, direction, population, offered
  exposure and sample denominator; do not add overlapping percentile values.
- Geographic/cohort investigations require actual qualified location, mapping,
  exposure and selection information; no spatial engine is included.
- Required flags are synthetic or independently established operator assertions.
  A missing, stale, ambiguous, or unsupported result is unknown, not false.
  Public units are draft, read-only, with no network modification or authorization.

## Try it

```sh
aiku validate knowledge/packs/qos-latency
aiku search knowledge/packs/qos-latency --observation knowledge/packs/qos-latency/example-observation.yaml --top-k 5
aiku assess knowledge/packs/qos-latency --observation knowledge/packs/qos-latency/example-observation.yaml --unit qos.lat.pdb-exceedance
aiku evidence-plan knowledge/packs/qos-latency --observation examples/evidence-bindings/qos-incomplete-observation.yaml --unit qos.lat.pdb-exceedance --bindings examples/evidence-bindings/qos-latency-catalog.yaml --capabilities examples/capabilities/telecom-v0.2.yaml
```

See the [QoS evidence recipe](../../../examples/recipes/qos-pdb-gap.md).
No connector, packet classifier, raw trace processing or field validation is included.
