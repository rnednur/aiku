# Qualitative coverage audit (v0.17)

A catalog use case is an engineering question or workflow, not a knowledge
unit. Coverage is a reviewed **many-to-many relationship**. A use case may
require several complementary or competing hypotheses; units can support more
than one use case. The size of the corpus alone does not measure coverage.

## Register contract

A separate register contains an ID/version, the exact pack ID/version set,
and rows containing stable case IDs, domain, title, qualitative support
classification, mapped unit IDs **and revisions**, and rationale. An optional
prior support classification is a dated historical snapshot, not proof that
the rubric was constant. Keep private registers outside the public repository.

- **Direct:** mapped draft hypotheses explicitly address the principal
  technical mechanism and discriminating evidence needed for the question.
  The data, analytics, parameter mappings, decisions and field tests can all
  remain external.
- **Partial:** relevant mechanisms are mapped, but the use case also needs
  missing domain-specific knowledge, measurement semantics, model, operator
  policy, or end-to-end analytical/optimization workflow.
- **Not covered:** no defensible mapping; do not invent a weak link merely to
  increase coverage.

An assessor uses actual unit title, hypothesis, applicability and evidence,
not keyword hits alone. Document the rationale/gap; an independent engineer
should review borderline decisions before claiming coverage. No coverage
class asserts production validity. Some support = direct + partial, with
the number of catalog cases (not units or mappings) as the denominator.

## Three independent readiness dimensions

1. Draft knowledge support: explicitly assigned by the register's author.
2. Pinned recipe metadata: count a case with at least one mapped unit whose
   required predicate has an exact-version validated recipe/capability
   binding. Also count cases with a mapped unit whose **every** required
   predicate has a pinned binding. Neither implies all hypotheses for a
   case are bound or actual connector availability. Unpinned history is not
   counted as an exact route. For the current public corpus there are 18
   units with 36 exact predicate bindings, not 18 executed recipes.
3. Live data and field readiness: **not assessed** by this validator.
   Actual source accessibility and authorization, sufficient independent
   evidence, vendor mappings, algorithm evaluation and operator review
   are external. Draft is not reviewed. No collection or execution is
   authorized.

The CLI rejects duplicate case IDs/links, unknown/stale unit revisions,
deprecated links, mismatched pack sets, inconsistent support/link states and
invalid pinned recipe references. Its result has domain counts, mapped links,
distinct mapped units, many-case unit reuse and unbound required predicates.
An unmapped unit is not necessarily redundant; repeated mapping is not a
duplicate hypothesis. Semantic overlap review is a separate engineering task.

```sh
aiku coverage-audit --register examples/coverage/synthetic-register.json --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
```

The bundled thirteen-case register is an independent public synthetic example,
not a real operator catalog or a report of private use-case coverage. The
contract accepts an authorized external register without changing/publishing
it. A caller decides where to store the resulting report. No private source,
row identifiers or audit mapping is included in this repository. Do not use
the public example counts as an estimate of telecom-wide coverage.
