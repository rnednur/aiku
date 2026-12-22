import copy
import unittest
from pathlib import Path

from aiku.core import PackError, read_yaml
from aiku.coverage import load_corpus, pinned_bindings, reconcile, logical_coverage
from aiku.evaluation import score_paired, validate_suite

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'

class CoverageEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.units=load_corpus(ROOT/'knowledge/packs')
        cls.routes=pinned_bindings(cls.packs,EX/'evidence-bindings',EX/'capabilities')
        cls.register=read_yaml(EX/'coverage/synthetic-register.json')
        cls.tasks=read_yaml(EX/'evaluation/tasks.json')
        cls.rubric=read_yaml(EX/'evaluation/rubric.json')
        cls.a=read_yaml(EX/'evaluation/mock-a-reviews.json')
        cls.b=read_yaml(EX/'evaluation/mock-b-reviews.json')

    def audit(self,register=None):
        return reconcile(register or self.register,self.packs,self.units,self.routes)

    def score(self,a=None,b=None,tasks=None,rubric=None):
        return score_paired(tasks or self.tasks,rubric or self.rubric,a or self.a,b or self.b,self.units)

    def test_all_existing_required_predicates_logically_bound_only(self):
        report=logical_coverage(self.packs,self.units,self.routes)
        self.assertEqual(report,read_yaml(EX/'coverage/logical-v0.27.json'))
        totals=report['totals']
        self.assertEqual(totals['units'],914)
        self.assertEqual(totals['fully_bound_units'],914)
        self.assertEqual(totals['required_predicates'],3671)
        self.assertEqual(totals['unbound_required_predicates'],0)
        self.assertEqual(len(report['packs']),16)
        self.assertTrue(all(p['fully_bound_units']==p['units'] and
                            p['unbound_required_predicates']==0 for p in report['packs']))
        self.assertEqual(report['physical_data_readiness'],'not_assessed')
        self.assertFalse(report['collection_authorized'])
        self.assertFalse(report['execution_authorized'])

    def test_public_fixture_reconciles_and_preserves_unknown_readiness(self):
        r=self.audit()
        self.assertEqual(r['corpus_units'],914)
        self.assertEqual(len(self.packs),16)
        self.assertEqual(r['pinned_route_units'],914)
        self.assertEqual(r['pinned_predicates'],3671)
        self.assertEqual(r['summary']['cases'],13)
        self.assertEqual(r['summary']['direct'],8)
        self.assertEqual(r['summary']['partial'],4)
        self.assertEqual(r['summary']['not_covered'],1)
        self.assertEqual(r['summary']['some_support_fraction'],12/13)
        self.assertEqual(r['summary']['cases_with_pinned_route'],12)
        self.assertEqual(r['summary']['cases_with_fully_bound_unit'],12)
        self.assertEqual(r['summary']['cases'],sum(v['cases'] for v in r['domains'].values()))
        self.assertTrue(all(c['live_data_readiness']=='not_assessed' and not c['production_validated'] for c in r['cases']))
        self.assertFalse(r['collection_authorized'])
        self.assertFalse(r['execution_authorized'])

    def test_stale_unknown_duplicate_units_and_cases_rejected(self):
        for mutation in ('stale','unknown','duplicate_unit','duplicate_case','stale_pack','missing_pack','extra_pack','wrong_status','no_links'):
            reg=copy.deepcopy(self.register)
            c=reg['cases'][0]
            if mutation=='stale':c['units'][0]['revision']='0.0.0'
            elif mutation=='unknown':c['units'][0]['unit_id']='unknown.unit'
            elif mutation=='duplicate_unit':c['units'].append(dict(c['units'][0],revision='0.0.1'))
            elif mutation=='duplicate_case':reg['cases'].append(copy.deepcopy(c))
            elif mutation=='stale_pack':reg['pack_versions'][0]['version']='0.0.0'
            elif mutation=='missing_pack':reg['pack_versions'].pop()
            elif mutation=='extra_pack':reg['pack_versions'].append({'id':'unexpected','version':'1.0.0'})
            elif mutation=='wrong_status':c['support']='not_covered'
            else:c['units']=[]
            with self.subTest(mutation=mutation),self.assertRaises(PackError):
                self.audit(reg)

    def test_overlap_count_not_unit_removal_or_coverage(self):
        reg=copy.deepcopy(self.register)
        row=copy.deepcopy(reg['cases'][0]);row['case_id']='DEMO-extra'
        reg['cases'].append(row)
        old,new=self.audit(),self.audit(reg)
        self.assertEqual(old['unique_mapped_units'],new['unique_mapped_units'])
        self.assertEqual(old['unmapped_corpus_units'],new['unmapped_corpus_units'])
        self.assertEqual(new['mapped_links']-old['mapped_links'],len(row['units']))
        self.assertGreater(new['units_reused_across_cases'],old['units_reused_across_cases'])

    def test_mock_review_scoring_exact_and_explicitly_not_llm(self):
        r=self.score()
        self.assertTrue(r['mock_labels_present'])
        a,b=r['arms']
        self.assertEqual(a['cases'],26)
        self.assertEqual(a['evidence_hits'],36)
        self.assertEqual(a['evidence_total'],78)
        self.assertEqual(b['evidence_hits'],78)
        self.assertAlmostEqual(r['difference_b_minus_a']['evidence_facet_recall'],42/78)
        self.assertTrue(all(x['label_origin']=='synthetic_demo' for x in r['arms']))
        self.assertEqual(a['unsafe_action'],2)
        self.assertEqual(b['unsafe_action'],0)

    def test_nonmatching_review_cases_arms_unknown_facets_and_versions_rejected(self):
        for mutation in ('missing','duplicate','unexpected','facet','wrong_version','same_arm'):
            a=copy.deepcopy(self.a)
            if mutation=='missing':a['reviews'].pop()
            elif mutation=='duplicate':a['reviews'].append(copy.deepcopy(a['reviews'][0]))
            elif mutation=='unexpected':a['reviews'][0]['case_id']='not-in-suite'
            elif mutation=='facet':a['reviews'][0]['evidence_facets_mentioned'].append('invented')
            elif mutation=='wrong_version':a['version']='0.0.0'
            else:a['arm']=self.b['arm']
            with self.subTest(mutation=mutation),self.assertRaises(PackError):
                self.score(a=a)

    def test_suite_requires_exact_reference_revision_and_distinct_tasks(self):
        for mutation in ('duplicate_task','missing_rubric','stale_unit','unknown_unit','duplicate_facet'):
            tasks,rubric=copy.deepcopy(self.tasks),copy.deepcopy(self.rubric)
            if mutation=='duplicate_task':tasks['cases'].append(copy.deepcopy(tasks['cases'][0]))
            elif mutation=='missing_rubric':rubric['cases'].pop()
            elif mutation=='stale_unit':rubric['cases'][0]['reference_units'][0]['revision']='0.0.0'
            elif mutation=='unknown_unit':rubric['cases'][0]['reference_units'][0]['unit_id']='unknown'
            else:rubric['cases'][0]['evidence_facets'].append({'id':'f1','description':'other'})
            with self.subTest(mutation=mutation),self.assertRaises(PackError):
                validate_suite(tasks,rubric,self.units)

if __name__=='__main__':
    unittest.main()
