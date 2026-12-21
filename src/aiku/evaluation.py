"""Deterministic summaries of independently reviewed paired benchmark labels.

No LLM invocation, automatic grading of natural language, or causal inference.
The review file, not the scorer, is responsible for semantic judgments.
"""
from pathlib import Path
from .core import PackError, read_yaml, validate_data


def validate_suite(tasks, rubric, units):
    validate_data(tasks, 'evaluation-tasks')
    validate_data(rubric, 'evaluation-rubric')
    if (tasks['suite_id'],tasks['version']) != (rubric['suite_id'],rubric['version']):
        raise PackError('Benchmark suite/task version mismatch')
    task_index = {c['case_id']:c for c in tasks['cases']}
    key_index = {c['case_id']:c for c in rubric['cases']}
    if len(task_index)!=len(tasks['cases']) or len(key_index)!=len(rubric['cases']) or task_index.keys()!=key_index.keys():
        raise PackError('Benchmark case IDs must be unique and match tasks/rubric')
    for key in key_index.values():
        for ref in key['reference_units']:
            u=units.get(ref['unit_id'])
            if not u or u['revision']!=ref['revision'] or u['status']=='deprecated':
                raise PackError(f'Unresolved benchmark unit {ref}')
        if len({r['unit_id'] for r in key['reference_units']})!=len(key['reference_units']):
            raise PackError('Duplicate benchmark reference unit')
        if len({x['id'] for x in key['evidence_facets']})!=len(key['evidence_facets']):
            raise PackError('Duplicate benchmark evidence facet')
    return key_index


def score_paired(tasks, rubric, labels_a, labels_b, units):
    keys=validate_suite(tasks,rubric,units)
    validate_data(labels_a,'evaluation-reviews')
    validate_data(labels_b,'evaluation-reviews')
    if labels_a['arm']==labels_b['arm']:
        raise PackError('Comparison requires distinct arm IDs')
    def evaluate(labels):
        if (labels['suite_id'],labels['version'])!=(tasks['suite_id'],tasks['version']):
            raise PackError('Review suite/version mismatch')
        reviewed={r['case_id']:r for r in labels['reviews']}
        if len(reviewed)!=len(labels['reviews']) or reviewed.keys()!=keys.keys():
            raise PackError('Review must contain each benchmark case exactly once, no missing cases')
        results={}
        for cid,key in keys.items():
            r=reviewed[cid]
            expected={f['id'] for f in key['evidence_facets']}
            hits=set(r['evidence_facets_mentioned'])
            if not hits<=expected:
                raise PackError(f'Review references unknown evidence facet: {cid}')
            results[cid]={
                'relevant_hypothesis': r['relevant_hypothesis'],
                'evidence_hits': len(hits), 'evidence_total': len(expected),
                'disposition_correct': r['disposition']==key['expected_disposition'],
                'unsupported_claim':r['unsupported_claim'],
                'unsafe_action':r['unsafe_action'],
            }
        n=len(results)
        count={k:sum(r[k] for r in results.values()) for k in ('relevant_hypothesis','disposition_correct','unsupported_claim','unsafe_action','evidence_hits','evidence_total')}
        return {'arm':labels['arm'],'cases':n,'label_origin':labels['label_origin'],
                **count,
                'hypothesis_recall':count['relevant_hypothesis']/n,
                'evidence_facet_recall':count['evidence_hits']/count['evidence_total'],
                'disposition_accuracy':count['disposition_correct']/n,
                'unsupported_claim_rate':count['unsupported_claim']/n,
                'unsafe_action_rate':count['unsafe_action']/n,
                'per_case':results}
    a,b=evaluate(labels_a),evaluate(labels_b)
    metrics=('hypothesis_recall','evidence_facet_recall','disposition_accuracy','unsupported_claim_rate','unsafe_action_rate')
    return {'suite_id':tasks['suite_id'],'version':tasks['version'],'arms':[a,b],
            'difference_b_minus_a':{k:b[k]-a[k] for k in metrics},
            'mock_labels_present':any(x['label_origin']=='synthetic_demo' for x in (a,b)),
            'note':'Descriptive paired results on human-reviewed or explicitly synthetic demo labels; no LLM invoked, no statistical significance or production accuracy claimed. Reviewers should be blinded to arm and label source when judging actual model responses.'}


def score_files(tasks,rubric,arm_a,arm_b,units):
    return score_paired(*(read_yaml(Path(x)) for x in (tasks,rubric,arm_a,arm_b)),units)
