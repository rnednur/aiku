"""Synthetic metadata discovery, exact pins and conservative join regression tests."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from aiku.core import PackError, read_yaml
from aiku.coverage import load_corpus, pinned_bindings
from aiku.discovery import discover, review_discovery, source_contracts, discovery_files
from aiku.integration import _digest, _key
from aiku.onboarding import intake, review_intake

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'examples/discovery'


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.units=load_corpus(ROOT/'knowledge/packs')
        cls.routes=pinned_bindings(cls.packs,ROOT/'examples/evidence-bindings',ROOT/'examples/capabilities',include_contract=True)
        cls.contracts=source_contracts(ROOT/'examples/capabilities')
        base=ROOT/'examples/onboarding'
        cls.vendor=review_intake(intake(read_yaml(base/'manifest.json'),base/'documents'),read_yaml(base/'review.json'),cls.packs,cls.units,cls.routes)
        cls.inventory=read_yaml(FIXTURE/'inventory.json')
        cls.request=read_yaml(FIXTURE/'request.json')
        cls.review=read_yaml(FIXTURE/'review.json')
        cls.report=cls.discover()

    @classmethod
    def discover(cls,inventory=None,request=None,vendor='default'):
        return discover(cls.inventory if inventory is None else inventory,
                        cls.request if request is None else request,cls.packs,cls.units,cls.routes,
                        cls.contracts,cls.vendor if vendor=='default' else vendor)

    @classmethod
    def reviewed(cls,inventory=None,request=None,review=None,vendor='default'):
        return review_discovery(cls.inventory if inventory is None else inventory,
                          cls.request if request is None else request,cls.review if review is None else review,
                          cls.packs,cls.units,cls.routes,cls.contracts,cls.vendor if vendor=='default' else vendor)

    def change_inventory(self,mutate):
        inv,req=deepcopy(self.inventory),deepcopy(self.request)
        mutate(inv)
        req['inventory_digest']=_digest(inv)
        return inv,req

    def source(self,report,name):
        return next(s for s in report['sources'] if s['source']['id']==name)

    def target(self,report,eid='e2'):
        return next(t for t in report['targets'] if t['unit_id']=='nr.mc.scg-active-no-data' and t['evidence_id']==eid)

    def test_pilot_coverage_gaps_and_reusable_sources(self):
        r=self.report
        self.assertEqual(r,self.discover())
        draft=self.reviewed()
        summary={'counts':r['counts'],'source_states':{s['source']['id']:s['state'] for s in r['sources']},
                 'target_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['targets']},
                 'join_rejections':len(r['join_rejections']),'reviewed_targets':len(draft['reviewed_targets'])}
        self.assertEqual(summary,read_yaml(FIXTURE/'expected-summary.json'))
        self.assertEqual(r['counts']['units'],914)
        self.assertEqual(r['counts']['pinned_required_predicates'],3671)
        self.assertEqual(r['counts']['fully_bound_units'],914)
        self.assertEqual(self.target(r,'e2')['candidate_ids'],self.target(r,'e3')['candidate_ids'])
        self.assertEqual(self.target(r,'symptom')['state'],'missing_source_candidate')
        self.assertEqual(self.target(r,'e1')['state'],'missing_source_candidate')
        self.assertEqual(next(t for t in r['targets'] if t['unit_id']=='ims.voice.caller-cancel')['state'],
                         'missing_source_candidate')
        self.assertEqual(next(t for t in r['targets'] if t['unit_id']=='time.int.aggregation-window-gap')['state'],
                         'missing_source_candidate')
        self.assertEqual(len(draft['selected_sources']),4)
        self.assertEqual(len(draft['reviewed_targets']),2)
        self.assertTrue(draft['draft_only'])
        self.assertFalse(draft['collection_authorized'])
        self.assertFalse(draft['execution_authorized'])
        self.assertEqual(draft['inventory_digest'],self.request['inventory_digest'])

    def test_missing_logical_route_in_partial_catalog(self):
        routes=deepcopy(self.routes)
        request=deepcopy(self.request)
        uid='time.int.aggregation-window-gap'
        routes[uid].pop('symptom')
        target=next(t for t in request['targets'] if t['unit_id']==uid)
        target['route']=None
        r=discover(self.inventory,request,self.packs,self.units,routes,self.contracts,self.vendor)
        self.assertEqual(next(t for t in r['targets'] if t['unit_id']==uid)['state'],
                         'missing_logical_route')

    def test_native_provenance_and_split_join(self):
        s=self.source(self.report,'synthetic.delivery_outcomes')
        c=s['candidates'][0]
        self.assertEqual(len(c['tables']),2)
        self.assertEqual(len(c['joins']),1)
        self.assertEqual(len(c['joins'][0]['key_pairs']),5)
        mapped=next(f for f in c['field_mappings'] if f['role']=='delivered_bytes')
        self.assertEqual(mapped['native_id'],'synthetic.delivery.unique')
        self.assertIn(mapped['vendor_candidate_id'],[d['candidate_id'] for s in self.vendor['source_mappings'] for d in s['definitions']])
        self.assertEqual(len(self.target(self.report)['alignment_joins']),4)
        self.assertEqual(len(self.report['join_rejections']),3)

    def test_name_unit_stale_and_bad_join_cannot_qualify(self):
        s=self.source(self.report,'synthetic.delivery_outcomes')
        wrong=next(h for h in s['field_hits'] if h['table']['id']=='synthetic.table.wrong_unit' and h['role']=='delivered_bytes')
        self.assertIn('type_unit_or_aggregation_mismatch',wrong['blockers'])
        demand=self.source(self.report,'synthetic.demand')
        weak=next(h for h in demand['field_hits'] if h['table']['id']=='synthetic.table.name_only' and h['role']=='eligible_backlog')
        self.assertIn('name_only_requires_semantic_annotation',weak['blockers'])
        stale=next(h for h in demand['field_hits'] if h['table']['id']=='synthetic.table.stale_backlog' and h['role']=='eligible_backlog')
        self.assertIn('metadata_stale',stale['blockers'])
        reasons={reason for j in self.report['join_rejections'] for reason in j['reasons']}
        self.assertIn('relationship_or_cardinality_unqualified',reasons)
        self.assertIn('join_does_not_cover_exact_unique_grain',reasons)

    def test_pins_and_route_drift(self):
        for change in (
            lambda r:r.update(inventory_digest='0'*64),
            lambda r:r['profiles'][0].update(source_contract_digest='0'*64),
            lambda r:r['targets'][2]['route'].update(capability_version='9.0.0'),
            lambda r:r['targets'][0].update(route=r['targets'][2]['route']),
            lambda r:r['targets'][0].update(unit_revision='9.0.0'),
            lambda r:r['profiles'].append(deepcopy(r['profiles'][0])),
            lambda r:r['targets'].append(deepcopy(r['targets'][0])),
            lambda r:r.update(vendor_draft_digest='0'*64),
        ):
            req=deepcopy(self.request);change(req)
            with self.subTest(change=change),self.assertRaises(PackError):
                self.discover(request=req)
        inv=deepcopy(self.inventory);inv['tables'][0]['description']+=' changed'
        with self.assertRaises(PackError):self.discover(inventory=inv)

    def test_ambiguous_candidate_requires_reviewer_and_join_alignment(self):
        def change(inv):
            twin=deepcopy(inv['tables'][0]);twin['id']='synthetic.table.bearer_twin';inv['tables'].append(twin)
            edge=deepcopy(inv['joins'][0]);edge['id']='synthetic.join.twin_demand';edge['left']['id']=twin['id'];inv['joins'].append(edge)
        inv,req=self.change_inventory(change)
        report=self.discover(inv,req)
        source=self.source(report,'synthetic.bearer_inventory')
        self.assertEqual(source['state'],'ambiguous_candidates')
        self.assertEqual(self.target(report)['state'],'ambiguous_source_candidates')
        review=deepcopy(self.review);review['discovery_digest']=report['discovery_digest']
        for s in review['selections']:
            row=self.source(report,s['source']['id'])
            s['candidate_id']=row['candidates'][0]['candidate_id']
        result=self.reviewed(inv,req,review)
        self.assertEqual(len(result['reviewed_targets']),2)

    def test_missing_declared_join_between_sources_blocks_target(self):
        inv,req=self.change_inventory(lambda i:i['joins'].pop(1))
        report=self.discover(inv,req)
        self.assertEqual(self.target(report)['state'],'cross_source_join_unresolved')
        self.assertTrue(all(s['state']=='unique_candidate' for s in report['sources'] if s['candidates']))

    def test_split_join_cannot_be_guessed(self):
        inv,req=self.change_inventory(lambda i:i['joins'].pop(3))
        report=self.discover(inv,req)
        self.assertEqual(self.source(report,'synthetic.delivery_outcomes')['state'],'no_candidate')
        self.assertEqual(self.target(report)['state'],'missing_source_candidate')

    def test_grain_nullable_context_and_temporal_checks(self):
        for change in (
            lambda i:i['tables'][0].update(unique_grain_declared=False),
            lambda i:i['tables'][0]['columns'][0].update(nullable=True),
            lambda i:i['tables'][0].update(context={**i['context'],'software':'9.0.0'}),
            lambda i:i['tables'][0].update(time_basis='event'),
            lambda i:i['tables'][0].update(observed_at='2026-12-21T12:06:00Z'),
        ):
            inv,req=self.change_inventory(change);report=self.discover(inv,req)
            with self.subTest(change=change):
                self.assertEqual(self.source(report,'synthetic.bearer_inventory')['state'],'no_candidate')
                self.assertEqual(self.target(report)['state'],'missing_source_candidate')

    def test_inconsistent_scope_is_reported_not_inferred(self):
        req=deepcopy(self.request)
        req['profiles'][0]['scope_bindings'].pop()
        r=self.discover(request=req)
        self.assertEqual(self.target(r)['state'],'scope_alignment_unresolved')
        req=deepcopy(self.request)
        req['profiles'][0]['scope_bindings'][0]['scope_field']='unrelated_scope'
        self.assertEqual(self.target(self.discover(request=req))['state'],'scope_alignment_unresolved')

    def test_native_anchor_requires_reviewed_definition(self):
        req=deepcopy(self.request);req.pop('vendor_draft_digest')
        r=self.discover(request=req,vendor=None)
        self.assertEqual(self.target(r)['state'],'missing_source_candidate')
        self.assertIn('bearer_leg_role',self.source(r,'synthetic.bearer_inventory')['missing_roles'])
        vendor=deepcopy(self.vendor);vendor['source_mappings'][0]['definitions'][0]['record']['definition']='changed'
        with self.assertRaises(PackError):self.discover(vendor=vendor)

    def test_reviewed_native_aggregation_and_scope_boundary_conflicts(self):
        inv,req=self.change_inventory(lambda i:i['tables'][1]['columns'][-1].update(aggregation='sum'))
        next(f for f in req['profiles'][1]['fields'] if f['role']=='eligible_backlog')['aggregation']='sum'
        report=self.discover(inv,req)
        self.assertEqual(self.source(report,'synthetic.demand')['state'],'no_candidate')
        self.assertTrue(any('native_definition_unreviewed_or_mismatched' in h['blockers']
                            for h in self.source(report,'synthetic.demand')['field_hits']))
        req=deepcopy(self.request)
        for profile in req['profiles']:
            for b in profile['scope_bindings']:
                if b['scope_field']=='window_start': b['role']='window_end'
                elif b['scope_field']=='window_end': b['role']='window_start'
        self.assertEqual(self.target(self.discover(request=req))['state'],'scope_alignment_unresolved')

    def test_inventory_and_join_referential_validation(self):
        for change in (
            lambda i:i['tables'].append(deepcopy(i['tables'][0])),
            lambda i:i['tables'][0]['columns'].append(deepcopy(i['tables'][0]['columns'][0])),
            lambda i:i['tables'][0]['grain_columns'].append('unavailable'),
            lambda i:i['joins'][0]['right'].update(version='9.0.0'),
            lambda i:i['joins'][0]['key_pairs'][0].update(left_column='missing'),
            lambda i:i['joins'][0]['key_pairs'].append(deepcopy(i['joins'][0]['key_pairs'][0])),
        ):
            inv,req=self.change_inventory(change)
            with self.subTest(change=change),self.assertRaises(PackError):self.discover(inv,req)

    def test_review_fail_closed(self):
        for change in (
            lambda r:r.update(discovery_digest='0'*64),
            lambda r:r['selections'][0].update(candidate_id='0'*64),
            lambda r:r['selections'].pop(),
            lambda r:r['selections'].append(deepcopy(r['selections'][0])),
            lambda r:r['target_reviews'][0].update(evidence_id='e1'),
        ):
            rev=deepcopy(self.review);change(rev)
            with self.subTest(change=change),self.assertRaises(PackError):self.reviewed(review=rev)

    def test_private_paths_no_runtime_output(self):
        inv,req,vendor=deepcopy(self.inventory),deepcopy(self.request),deepcopy(self.vendor)
        inv['mode']=req['mode']=vendor['mode']='private_review'
        vendor['synthetic_overlay']=None;vendor['draft_digest']=_digest({k:v for k,v in vendor.items() if k!='draft_digest'})
        req['inventory_digest']=_digest(inv);req['vendor_draft_digest']=vendor['draft_digest']
        report=self.discover(inv,req,vendor)
        review=deepcopy(self.review);review['mode']='private_review';review['discovery_digest']=report['discovery_digest']
        draft=self.reviewed(inv,req,review,vendor)
        self.assertTrue(draft['draft_only']);self.assertFalse(draft['execution_authorized'])
        self.assertNotIn('synthetic_overlay',draft)
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            for name,data in [('inventory',inv),('request',req),('vendor',vendor)]:
                (tmp/(name+'.json')).write_text(json.dumps(data))
            with self.assertRaises(PackError):
                discovery_files(tmp/'inventory.json',tmp/'request.json',ROOT/'private-discovery.json',
                    ROOT/'knowledge/packs',ROOT/'examples/evidence-bindings',ROOT/'examples/capabilities',tmp/'vendor.json')


if __name__=='__main__':
    unittest.main()
