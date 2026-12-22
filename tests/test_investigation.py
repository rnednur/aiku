import copy
import unittest
from pathlib import Path

from aiku.core import PackError, load_pack, load_observation, read_yaml, search, assess
from aiku.coverage import load_corpus, pinned_bindings
from aiku.data_capabilities import load_capabilities, validate_capability_bindings
from aiku.evidence_bindings import load_bindings, evidence_plan
from aiku.investigation import plan_investigations

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT/'examples'
PACK = ROOT/'knowledge/packs/investigation-intelligence'
CAT = EX/'capabilities/telecom-v0.8.yaml'
PREFIX = 'invest.int.'


class InvestigationKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(PACK)
        cls.cat = load_capabilities(CAT)
        cls.old = load_capabilities(EX/'capabilities/telecom-v0.7.yaml')

    def test_36_units_and_synthetic_fixtures(self):
        self.assertEqual(len(self.pack.units), 36)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 112)
        self.assertEqual(len(self.pack.manifest['sources']), 10)
        fixtures = {p.stem: p for p in (PACK/'fixtures').glob('*.yaml')}
        fixtures['silent-trigger-gap'] = PACK/'example-observation.yaml'
        self.assertEqual({PREFIX+s for s in fixtures}, set(self.pack.units))
        for slug, path in fixtures.items():
            with self.subTest(slug=slug):
                uid = PREFIX+slug
                u = self.pack.units[uid]
                self.assertEqual(u['status'], 'draft')
                self.assertEqual(u['parameters'], [])
                self.assertEqual(len(set(u['competing_hypotheses'])), 3)
                self.assertTrue(all(not i['parameters'] and not i['predicted_effects'] for i in u['interventions']))
                obs = load_observation(path)
                self.assertEqual([c['unit_id'] for c in search(self.pack,obs)], [uid])
                checked = assess(self.pack,obs,uid)
                self.assertEqual([e['state'] for e in checked['evidence']], ['true']*4)
                self.assertFalse(checked['execution_authorized'])
                self.assertIn('Unit is not reviewed', checked['interventions'][0]['block_reasons'])
                metric = u['evidence'][-1]['condition']['metric']
                val = obs['metrics'].pop(metric)
                self.assertEqual(assess(self.pack,obs,uid)['evidence'][-1]['state'],'unknown')
                obs['metrics'][metric] = {**val, 'value':0}
                self.assertEqual(assess(self.pack,obs,uid)['evidence'][-1]['state'],'false')

    def test_preserve_catalog_contracts(self):
        self.assertEqual(len(self.cat['sources']),74)
        self.assertEqual(len(self.cat['capabilities']),132)
        self.assertEqual(sum(c['kind']=='primitive' for c in self.cat['capabilities']),74)
        for key in ('sources','capabilities'):
            old = {c['id']:c for c in self.old[key]}
            new = {c['id']:c for c in self.cat[key]}
            self.assertEqual(old,{k:new[k] for k in old})

    def test_10_predicate_complete_route_overlays(self):
        paths = sorted(p for p in (EX/'evidence-bindings').glob('investigation-*-catalog.yaml')
                       if p.with_name(p.name.replace('-catalog.yaml','-unresolved.yaml')).is_file())
        self.assertEqual(len(paths),10)
        for path in paths:
            slug = path.name.removeprefix('investigation-').removesuffix('-catalog.yaml')
            uid = PREFIX+slug
            obs = load_observation(path.with_name(path.name.replace('-catalog.yaml','-unresolved.yaml')))
            with self.subTest(slug=slug):
                self.assertEqual(search(self.pack,obs),[])
                overlay = load_bindings(path,self.pack)
                self.assertEqual({b['evidence_id'] for b in overlay['bindings']},{'symptom','e1','e2','e3'})
                r = evidence_plan(self.pack,obs,uid,binding_path=path,capability_path=CAT)
                self.assertEqual([e['disposition'] for e in r['evidence']],['bound_unknown']*4)
                self.assertFalse(r['execution_authorized'])
                self.assertFalse(r['collection_authorized'])
                bad=copy.deepcopy(overlay)
                bad['bindings'][0]['scope_fields'].remove('case_token')
                with self.assertRaises(PackError):
                    validate_capability_bindings(bad,self.cat)
                bad=copy.deepcopy(overlay)
                bad['bindings'][0]['source_refs'].pop()
                with self.assertRaises(PackError):
                    validate_capability_bindings(bad,self.cat)
                with self.assertRaises(PackError):
                    evidence_plan(self.pack,obs,uid,binding_path=path,capability_path=EX/'capabilities/telecom-v0.7.yaml')


class InvestigationPlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs, cls.units = load_corpus(ROOT/'knowledge/packs')
        cls.routes = pinned_bindings(cls.packs, EX/'evidence-bindings',EX/'capabilities',include_contract=True)
        cls.data = read_yaml(EX/'investigation/queue-snapshot.json')

    def plan(self, data=None):
        return plan_investigations(data or self.data,self.packs,self.units,self.routes)

    def only(self, *names):
        d = copy.deepcopy(self.data)
        d['cases'] = [c for c in d['cases'] if c['case_id'] in {'synthetic.'+x for x in names}]
        return d

    def test_snapshot_outcomes_and_trace(self):
        before = copy.deepcopy(self.data)
        r = self.plan()
        self.assertEqual(before,self.data)
        self.assertEqual(self.plan(),r)
        self.assertEqual(r['planned_cases'],1)
        self.assertEqual(r['proposed_assertion_requests'],3)
        self.assertEqual(r['remaining_assertion_quota'],0)
        self.assertEqual(len(r['input_sha256']),64)
        decisions = {c['case_id'].removeprefix('synthetic.'):c['decision'] for c in r['cases']}
        self.assertEqual(decisions, {
            'a-plan':'propose_evidence_review','b-duplicate':'defer_exact_duplicate',
            'c-protected':'escalate_protection','d-wait':'defer_not_before',
            'e-budget':'defer_budget','f-unbound':'defer_budget',
            'g-supported':'review_supported_candidates','h-refuted':'review_listed_candidates_refuted',
            'i-active':'already_active','j-expired':'escalate_deadline',
            'k-attempts':'escalate_attempts','l-unknown-policy':'escalate_policy',
            'm-incompatible':'review_no_compatible_candidate'})
        for k in ('collection_authorized','execution_authorized','dispatch_performed','state_mutated'):
            self.assertFalse(r[k])
        proposed = next(c for c in r['cases'] if c['decision']=='propose_evidence_review')
        self.assertEqual(len({e['unit_id'] for e in proposed['evidence_requests']}),2)
        self.assertEqual(proposed['unselected_bound_unknown_count'],5)
        for row in proposed['evidence_requests']:
            self.assertEqual(row['route']['catalog_version'],'0.8.0')
            self.assertTrue(row['route']['source_contracts'])
            self.assertIn('case_token',{f['id'] for f in row['route']['scope_fields']})
        self.assertTrue(all(not c['evidence_requests'] for c in r['cases'] if c['decision']!='propose_evidence_review'))

    def test_partial_catalog_retains_unbound_review(self):
        d=self.only('f-unbound')
        uid='invest.int.feedback-promotion-gap'
        routes=copy.deepcopy(self.routes)
        routes.pop(uid)
        result=plan_investigations(d,self.packs,self.units,routes)
        self.assertEqual(result['cases'][0]['decision'],'review_unbound_evidence')
        self.assertEqual(result['proposed_assertion_requests'],0)
        self.assertFalse(result['collection_authorized'])
        self.assertFalse(result['execution_authorized'])

    def test_order_independent_and_no_budget_overrun(self):
        data=copy.deepcopy(self.data)
        data['cases'].reverse()
        r=self.plan(data)
        self.assertEqual(r['cases'],self.plan()['cases'])
        data['policy']['max_requests']=0
        r=self.plan(data)
        self.assertEqual(r['proposed_assertion_requests'],0)
        self.assertEqual(r['planned_cases'],0)

    def test_dedup_requires_confirmed_matching_scope_candidate_set_observation(self):
        for mut in ('scope','window','candidate','episode','correlation','observation','priority','trigger'):
            d=self.only('a-plan','b-duplicate')
            d['policy'].update(max_cases=2,max_requests=10)
            c=d['cases'][1]
            if mut=='scope': c['scope_token']='synthetic.other-scope'
            elif mut=='window':c['window_start']='2026-12-22T10:00:00Z'
            elif mut=='candidate': c['hypotheses'].pop()
            elif mut=='episode':c['episode_token']='synthetic.other-episode'
            elif mut=='correlation':c['correlation_confirmed']=None
            elif mut=='observation':c['observation']['observation_id']='synthetic.revised-observation'
            elif mut=='priority':c['priority']='normal'
            else:c['trigger_at']='2026-12-22T12:01:00Z'
            with self.subTest(mut=mut):
                r=self.plan(d)
                self.assertEqual(r['planned_cases'],2)
                self.assertTrue(all(c['decision']=='propose_evidence_review' for c in r['cases']))

    def test_active_exact_duplicate_and_policy_gates_precede_dedup(self):
        d=self.only('a-plan','b-duplicate')
        d['cases'][0]['status']='active'
        r=self.plan(d)
        self.assertEqual(r['planned_cases'],0)
        self.assertEqual(r['cases'][1]['decision'],'defer_exact_duplicate')
        d['cases'][1]['protected_scope']=None
        self.assertEqual(self.plan(d)['cases'][1]['decision'],'escalate_protection')
        d['policy']['planning_allowed']=None
        self.assertTrue(all(c['decision']=='escalate_policy' for c in self.plan(d)['cases']))

    def test_deadline_and_age_no_automatic_override(self):
        d=self.only('d-wait'); c=d['cases'][0]
        c['review_by']='2026-12-22T12:20:00Z'
        self.assertEqual(self.plan(d)['cases'][0]['decision'],'escalate_deadline')
        d=self.only('a-plan');d['policy']['max_wait_seconds']=300
        self.assertEqual(self.plan(d)['cases'][0]['decision'],'escalate_wait_age')

    def test_explicit_fresh_gate_conflict_escalates(self):
        d=self.only('a-plan')
        obs=d['cases'][0]['observation']
        obs['metrics']['research_critical_operation']['value']=1
        self.assertEqual(self.plan(d)['cases'][0]['decision'],'escalate_protection')
        obs['metrics']['research_critical_operation']['value']=0
        obs['metrics']['research_scope_approved']['value']=0
        self.assertEqual(self.plan(d)['cases'][0]['decision'],'escalate_policy')

    def test_supported_unresolved_refuted_candidates_remain_separate(self):
        d=self.only('g-supported')
        c=d['cases'][0]
        c['hypotheses'] += [
            {'unit_id':'invest.int.stop-premature','revision':'0.19.0'},
            {'unit_id':'invest.int.route-access-gap','revision':'0.19.0'}]
        sample=c['observation']['metrics']['investigation_review_gap_observed']
        c['observation']['metrics']['investigation_route_access_gap_discriminator']={**sample,'value':0}
        r=self.plan(d)['cases'][0]
        states={x['unit_id']:x['state'] for x in r['candidates']}
        self.assertEqual(states['invest.int.silent-trigger-gap'],'supported_by_supplied_evidence')
        self.assertEqual(states['invest.int.route-access-gap'],'refuted_by_supplied_evidence')
        self.assertEqual(states['invest.int.stop-premature'],'unresolved')
        self.assertEqual(r['decision'],'propose_evidence_review')
        self.assertEqual({x['unit_id'] for x in r['evidence_requests']},{'invest.int.stop-premature'})
        # Stale negative evidence cannot refute.
        c['observation']['metrics']['investigation_route_access_gap_discriminator']['observed_at']='2026-12-20T12:00:00Z'
        self.assertEqual(next(x for x in self.plan(d)['cases'][0]['candidates'] if x['unit_id']=='invest.int.route-access-gap')['state'],'unresolved')

    def test_cross_pack_request_versions_and_scope(self):
        d=self.only('a-plan')
        d['cases'][0]['hypotheses']=[
            {'unit_id':'site.en.energy-per-gb','revision':'0.18.0'},
            {'unit_id':'time.int.silent-service-degradation','revision':'0.16.0'}]
        r=self.plan(d)['cases'][0]
        pins={(x['unit_id'],x['evidence_id']):x['route']['catalog_version'] for x in r['evidence_requests']}
        self.assertEqual({uid for uid,_ in pins},{'site.en.energy-per-gb','time.int.silent-service-degradation'})
        for (uid,eid), version in pins.items():
            self.assertEqual(version,'0.7.0' if uid=='site.en.energy-per-gb' else
                             ('0.6.0' if eid in ('e2','e3') else '0.13.0'))
        self.assertEqual(r['decision'],'propose_evidence_review')

    def test_reject_invalid_and_unpinned_inputs(self):
        for mut in ('revision','uid','duplicate_candidate','duplicate_case','future_trigger','open_window','asof','mode','bad_deadline','bad_budget'):
            d=self.only('a-plan');c=d['cases'][0]
            if mut=='revision':c['hypotheses'][0]['revision']='0.0.0'
            elif mut=='uid':c['hypotheses'][0]['unit_id']='missing.unit'
            elif mut=='duplicate_candidate':c['hypotheses'].append(dict(c['hypotheses'][0]))
            elif mut=='duplicate_case':d['cases'].append(copy.deepcopy(c))
            elif mut=='future_trigger':c['trigger_at']='2026-12-23T00:00:00Z'
            elif mut=='open_window':c['window_end']='2026-12-23T00:00:00Z'
            elif mut=='asof':c['observation']['as_of']='2026-12-21T12:05:00Z'
            elif mut=='mode':c['observation']['mode']='live'
            elif mut=='bad_deadline':c['review_by']='2026-12-22T11:00:00Z'
            else:d['policy']['max_requests']=-1
            with self.subTest(mut=mut),self.assertRaises(PackError):
                self.plan(d)


if __name__=='__main__':
    unittest.main()
