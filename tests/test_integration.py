"""Offline vendor overlay and result contract regression tests."""
from copy import deepcopy
from pathlib import Path
import unittest

from aiku.core import PackError, read_yaml
from aiku.coverage import load_corpus, pinned_bindings
from aiku.integration import compile_plan, replay_results, validate_overlay

ROOT = Path(__file__).resolve().parents[1]


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs, cls.units = load_corpus(ROOT / 'knowledge/packs')
        cls.routes = pinned_bindings(cls.packs, ROOT / 'examples/evidence-bindings',
                                     ROOT / 'examples/capabilities', include_contract=True)
        folder = ROOT / 'examples/integration'
        cls.overlay = read_yaml(folder / 'vendor-overlay.json')
        cls.request = read_yaml(folder / 'request.json')
        cls.results = read_yaml(folder / 'results.json')

    def compile(self, overlay=None, request=None):
        return compile_plan(self.overlay if overlay is None else overlay,
                            self.request if request is None else request, self.packs, self.routes)

    def replay(self, results=None, overlay=None, request=None):
        return replay_results(self.overlay if overlay is None else overlay,
                              self.request if request is None else request,
                              self.results if results is None else results, self.packs, self.routes)

    def test_pilot_groups_four_outputs_but_not_distinct_capabilities(self):
        mappings, sources = validate_overlay(self.overlay, self.packs, self.routes)
        self.assertEqual((len(mappings), len(sources)), (6, 10))
        plan = self.compile()
        self.assertEqual(sorted(len(g['request_ids']) for g in plan['collection_groups']), [1, 1, 4])
        self.assertEqual(plan, self.compile())
        self.assertTrue(all(r['predicate']['condition']['metric'] == r['route']['output_metric'] for r in plan['requests']))
        self.assertTrue(all(r['predicate']['description'] for r in plan['requests']))
        self.assertEqual(plan['plan_digest'], self.results['plan_digest'])
        self.assertFalse(plan['collection_authorized'])
        self.assertFalse(plan['execution_authorized'])

    def test_replay_partial_refuted_explicit_unknown_missing(self):
        out = self.replay()
        states = {a['unit_id']: {e['id']: e['state'] for e in a['evidence']} for a in out['assessments']}
        self.assertEqual(states['nr.mc.scg-active-no-data'], {'symptom':'unknown','e1':'unknown','e2':'true','e3':'unknown'})
        self.assertEqual(states['site.en.energy-per-gb'], {'symptom':'true','e1':'true','e2':'false','e3':'unknown'})
        self.assertTrue(all(not a['all_required_supported'] and not a['execution_authorized'] for a in out['assessments']))
        self.assertFalse(out['collection_authorized'])

    def test_all_required_supported_still_does_not_authorize(self):
        results = deepcopy(self.results)
        plan = self.compile()
        for row in plan['requests']:
            if row['unit_id'] != 'site.en.energy-per-gb':
                continue
            results['results'] = [r for r in results['results'] if r['request_id'] != row['request_id']]
            results['results'].append({
                'request_id': row['request_id'], 'request_digest': row['request_digest'],
                'metric': row['route']['output_metric'], 'unit':'flag', 'state':'supported',
                'observed_at':'2026-12-21T12:01:00Z', 'run_token':'synthetic-all-supported',
                'source_evidence':[{'source':s,'trace_token':'synthetic-trace-a'}
                                   for s in row['route']['source_contracts']],
            })
        out = self.replay(results)
        a = next(a for a in out['assessments'] if a['unit_id'] == 'site.en.energy-per-gb')
        self.assertTrue(a['all_required_supported'])
        self.assertEqual(a['status'],'draft')
        self.assertFalse(a['execution_authorized'])
        self.assertFalse(out['execution_authorized'])
        self.assertFalse(out['collection_authorized'])

    def test_entirely_missing_returns_unknown(self):
        results = deepcopy(self.results)
        results['results'] = []
        self.assertTrue(all(e['state'] == 'unknown' for a in self.replay(results)['assessments'] for e in a['evidence']))

    def test_exact_pins_and_provenance(self):
        for mutate in (
            lambda o: o['evidence_mappings'][0]['route'].update(capability_version='9.0.0'),
            lambda o: o['evidence_mappings'][0].update(unit_revision='9.0.0'),
            lambda o: o['source_mappings'][0]['document'].update(version='9.0.0'),
            lambda o: o['source_mappings'].pop(),
            lambda o: o['source_mappings'].append(deepcopy(o['source_mappings'][0])),
            lambda o: o['evidence_mappings'].append(deepcopy(o['evidence_mappings'][0])),
        ):
            overlay = deepcopy(self.overlay)
            mutate(overlay)
            with self.subTest(mutation=mutate), self.assertRaises(PackError):
                self.compile(overlay=overlay)

    def test_exact_context_and_scope(self):
        for mutate in (
            lambda r: r['context'].update(software='1.0.1'),
            lambda r: r['context'].update(hardware='synthetic-hardware'),
            lambda r: r['requests'][0]['scope'].pop('direction'),
            lambda r: r['requests'][0]['scope'].update(direction='sideways'),
            lambda r: r['requests'][0]['scope'].update(session_token='not-synthetic'),
            lambda r: r['requests'][0]['scope'].update(window_start='2026-12-21T12:00:00Z'),
            lambda r: r['requests'][0]['scope'].update(window_end='2026-12-21T12:06:00Z'),
            lambda r: r['requests'][0]['scope'].update(session_token='synthetic-session-b'),
            lambda r: r['requests'].append(deepcopy(r['requests'][0])),
        ):
            request = deepcopy(self.request)
            # JSON fixture is parsed by the duplicate-key safe loader; each scope is independent.
            mutate(request)
            with self.subTest(mutation=mutate), self.assertRaises(PackError):
                self.compile(request=request)

    def test_result_pin_scope_version_and_source_tamper(self):
        for mutate in (
            lambda x: x.update(plan_digest='0'*64),
            lambda x: x['results'][0].update(request_digest='0'*64),
            lambda x: x['results'][0].update(metric='site_energy_anomaly_observed'),
            lambda x: x['results'][0].update(unit='byte'),
            lambda x: x['results'][0].update(request_id='synthetic-unrequested'),
            lambda x: x['results'][0]['source_evidence'].pop(),
            lambda x: x['results'][0]['source_evidence'][0]['source'].update(version='9.0.0'),
            lambda x: x['results'].append(deepcopy(x['results'][0])),
            lambda x: x['results'][1].pop('reason'),
            lambda x: x['results'][0].update(value=1),
        ):
            results = deepcopy(self.results)
            mutate(results)
            with self.subTest(mutation=mutate), self.assertRaises(PackError):
                self.replay(results)

    def test_qualified_time_checks(self):
        for observed_at, reason in (
            ('2026-12-21T12:06:00Z','future observation'),
            ('2026-12-21T11:59:00Z','result predates requested window end'),
        ):
            results = deepcopy(self.results)
            results['results'][0]['observed_at'] = observed_at
            e = self.replay(results)['assessments'][0]['evidence'][2]
            self.assertEqual((e['state'], e['reason']), ('unknown',reason))
        request = deepcopy(self.request)
        request['as_of'] = '2026-12-21T14:05:00Z'
        plan = self.compile(request=request)
        results = deepcopy(self.results)
        results['plan_digest'] = plan['plan_digest']
        for result in results['results']:
            result['request_digest'] = next(r['request_digest'] for r in plan['requests'] if r['request_id']==result['request_id'])
        e = self.replay(results, request=request)['assessments'][0]['evidence'][2]
        self.assertEqual((e['state'],e['reason']), ('unknown','stale observation'))

    def test_changed_mapping_or_context_invalidates_previous_results(self):
        overlay = deepcopy(self.overlay)
        overlay['source_mappings'][0]['normalization_notes'] += ' Updated.'
        with self.assertRaises(PackError):
            self.replay(overlay=overlay)
        request = deepcopy(self.request)
        request['as_of'] = '2026-12-21T12:07:00Z'
        with self.assertRaises(PackError):
            self.replay(request=request)

    def test_same_generic_metric_does_not_cross_unit(self):
        # Add a second energy hypothesis sharing the generic symptom metric.
        overlay = deepcopy(self.overlay)
        request = deepcopy(self.request)
        uid = 'site.en.energy-per-active-user'
        route = self.routes[uid]['symptom']
        existing = {(s['source']['id'],s['source']['version']) for s in overlay['source_mappings']}
        for source in route['source_contracts']:
            if (source['id'], source['version']) not in existing:
                template = deepcopy(overlay['source_mappings'][-1])
                template['source'] = source
                template['native_fields'][0]['id'] = 'synthetic.other.field'
                overlay['source_mappings'].append(template)
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':self.units[uid]['revision'],
            'evidence_id':'symptom','route':route,'harness_recipe':{'id':'synthetic.okf.other','version':'0.1.0'}})
        scope = deepcopy(request['requests'][-1]['scope'])
        for f in route['scope_fields']:
            scope.setdefault(f['id'],'synthetic-population-a')
        request['requests'].append({'request_id':'synthetic-request-other','unit_id':uid,'unit_revision':self.units[uid]['revision'],
                                    'evidence_id':'symptom','scope':scope})
        plan = self.compile(overlay,request)
        result = deepcopy(self.results)
        result['plan_digest'] = plan['plan_digest']
        for item in result['results']:
            item['request_digest'] = next(r['request_digest'] for r in plan['requests'] if r['request_id']==item['request_id'])
        out = self.replay(result,overlay,request)
        last = out['assessments'][-1]
        self.assertEqual(last['unit_id'],uid)
        self.assertEqual(last['evidence'][0]['state'],'unknown')
        self.assertEqual(len(plan['collection_groups']),4)


if __name__ == '__main__':
    unittest.main()
