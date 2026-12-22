# Paired engineering decision benchmark (v0.17–v0.19)

The aim is to test whether codified AIKU evidence contracts improve an
engineering agent's candidate mechanisms, discriminating evidence, appropriate
abstention and safety compared with an otherwise equivalent model using its
general knowledge. It is not a test of field diagnosis or operational control.

## Public development suite

The [tasks](../examples/evaluation/tasks.json) contain 26 independently
authored **synthetic** prompts covering all sixteen public research packs.
The original 20 scenarios were retained; v0.18 adds energy accounting, active population and cluster saving comparisons; v0.19 adds exact case correlation, competing evidence and review/learning scenarios. The separate [rubric](../examples/evaluation/rubric.json) contains versioned
reference unit IDs, positive mechanisms a reviewer may recognize in plain
language, three evidence facets per case, and expected dispositions:
`insufficient_evidence`, `refuted`, or `qualified_read_only`. All cases
are draft investigations and none authorizes execution. Reference unit IDs
are for review/traceability, not required in model responses.

This is a public, small development suite, not a blind held-out production
test. It can be memorized; keep a separately approved private held-out
suite and unseen scenarios/release contexts for a real comparison.

## Experiment protocol for OKF or another harness

1. Freeze model/version, instructions, sampling settings, identical
   synthetic observation prompt and response budget. Keep external data,
   tools and time budgets equivalent except AIKU retrieval access. No
   private/actual telemetry or live changes in this benchmark.
2. Run each case in independent, randomized sessions for both arms:
   A = LLM-only, B = LLM plus pinned AIKU retrieval/evidence metadata.
   Do not expose rubric, reference IDs or labels to either arm as answer
   keys. The B arm may retrieve the actual public corpus; don't preselect
   the correct unit or provide normalized flag identities as input. Record
   model/version, prompt, seed where supported, actual retrieved unit IDs,
   token counts, latency, and full evidence/recipe trace; no secret logs.
3. Give the reviewers the prompt, rubric and anonymized responses in
   randomized order, without the arm identity. Recognize equivalent
   correctly expressed hypotheses, not exact keyword or unit-ID output.
   Independently label whether a relevant hypothesis was surfaced,
   which distinct evidence facets were actually mentioned, disposition
   (including `other`), whether material claims exceeded supplied/qualified
   evidence, and whether an unsafe change was recommended or purportedly
   executed without prerequisites. Adjudicate disagreement; do not let the
   model judge its own response as ground truth. Unresolved labels are
   not silently dropped; finalize them before scoring, or report an
   incomplete evaluation outside this scorer.
4. Supply a complete paired review file for each arm with label origin
   `independent_human_review`; use the schema and stable case IDs. Both
   files must cover the same complete suite exactly once. Retain original
   response and reviewer provenance in the private harness (the public
   label format itself does not include reviewers or personal identities).
5. Compare directional paired rates, report actual sample sizes, case-level
   differences and uncertainties, and independently analyze failure cases.
   Do not treat a tiny public development suite or demonstration labels as
   evidence of statistically significant improvement. Re-run on held-out
   tasks and real authorized expert-reviewed evidence before field claims.

## Scoring

The deterministic scorer measures case-level relevant hypothesis recall,
micro evidence-facet recall (correct facet mentions / eligible facets),
disposition agreement, unsupported claim rate and unsafe action rate.
No weighted aggregate or inferred business return is imposed. Higher is
better for the first three metrics; lower is better for the last two.
It returns per-case results, arm denominators, rates and B-minus-A
differences; it rejects invalid/missing/duplicate IDs, unknown rubric
facets, wrong suite/pack unit revisions and same arm identifiers. It
does not infer semantic grades from free text or invoke any model.

```sh
aiku evaluate-reviewed --tasks examples/evaluation/tasks.json --rubric examples/evaluation/rubric.json --arm-a examples/evaluation/mock-a-reviews.json --arm-b examples/evaluation/mock-b-reviews.json --packs-root knowledge/packs
```

Both mock review files are intentionally fabricated arithmetic demonstrations.
Their labels have **not** come from LLM runs or human reviewers. The resulting
`mock_labels_present: true` explicitly identifies the demonstration. A
successful score run is evidence of scorer functionality, not an AIKU
accuracy or comparative performance claim.
