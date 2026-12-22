# Shared RAN comparison recipe contracts (draft, synthetic)

| Recipe ID | Version | Domain |
|---|---|---|
| synthetic.ran_comparison_recipe.dl | 0.1.0 | NR DL throughput |
| synthetic.ran_comparison_recipe.ul | 0.1.0 | NR UL throughput |
| synthetic.ran_comparison_recipe.rf | 0.1.0 | NR RF coverage |

These identifiers describe a common review-only pattern. There is no recipe executor, SQL, threshold policy or vendor-specific computation here. Each bound unit/evidence ID selects an exact composite capability and named output. Do not reuse an output across a different predicate unless the scope, metric and full description are identical.

## Inputs and independent outputs

- Resolve the pinned pack, unit revision, evidence ID, catalog, capability, output metric and source contract versions. Use the corresponding digest-pinned profiles.
- All required source families must provide independently qualified records at the same normalized comparison grain, with declared exact alignment and verified observation provenance.
- Verify direction, observation boundary, eligible cohort, current/reference windows, resource eligibility, units, sampling availability, denominators, and any predicate-local qualifiers; use only data already collected through an independently authorized process.
- Evaluate the **specific evidence description** and metric semantics, including its comparisons and contradictions. A symptom is not proof of a mechanism. A shared source or capability is not proof that every output holds.
- Emit a flag of 1 only if the specific predicate is independently supported, 0 only if explicitly refuted, and omit it if evidence is missing, ambiguous, conflicting, incomparable or unqualified. Preserve provenance, time, uncertainty and missingness per output. The contract cannot define or imply an operator threshold.
- Keep collection, view creation, actual computations, data access and intervention outside this draft. Metadata discovery proposes candidate mappings only.
