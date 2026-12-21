import copy
import json
from pathlib import Path
import tempfile
import unittest

from aiku.core import PackError, load_observation, load_pack
from aiku.data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies
from aiku.evidence_bindings import evidence_plan, load_bindings

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT/'examples/capabilities/telecom.yaml'
EX = ROOT/'examples/evidence-bindings'
VOICE = ROOT/'knowledge/packs/ims-voice'
MC = ROOT/'knowledge/packs/nr-multiconnectivity'

class DataCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=load_capabilities(CAT)
        cls.voice=load_pack(VOICE)
        cls.mc=load_pack(MC)
        cls.voice_binding=load_bindings(EX/'ims-voice-catalog.yaml',cls.voice)
        cls.mc_binding=load_bindings(EX/'nr-multiconnectivity-catalog.yaml',cls.mc)

    def invalid_catalog(self,change):
        data=copy.deepcopy(self.catalog);change(data)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'catalog.json';p.write_text(json.dumps(data))
            with self.assertRaises(PackError):load_capabilities(p)

    def invalid_binding(self,change):
        overlay=copy.deepcopy(self.voice_binding);change(overlay)
        with self.assertRaises(PackError):validate_capability_bindings(overlay,self.catalog)

    def test_inventory_and_reusable_primitives(self):
        caps=self.catalog['capabilities']
        self.assertEqual(len(caps),28)
        self.assertEqual(sum(c['kind']=='primitive' for c in caps),24)
        self.assertEqual(sum(c['kind']=='composite' for c in caps),4)
        self.assertEqual(len(self.catalog['sources']),24)
        voice=describe_dependencies(self.catalog,'synthetic.correlate_voice_direction')
        mc=describe_dependencies(self.catalog,'synthetic.correlate_leg_service')
        shared={c['id'] for c in voice}&{c['id'] for c in mc}
        self.assertEqual(shared,{'synthetic.bearer_inventory','synthetic.delivery_outcomes'})
        self.assertEqual(len(voice),7)
        self.assertEqual(voice[-1]['kind'],'composite')
        self.assertEqual(mc[-1]['kind'],'composite')

    def test_pinned_plans_resolve_without_collection(self):
        for pack,obs,overlay,unit in [
            (self.voice,'voice-incomplete-observation.yaml','ims-voice-catalog.yaml','ims.voice.media-one-way'),
            (self.mc,'incomplete-observation.yaml','nr-multiconnectivity-catalog.yaml','nr.mc.scg-active-no-data')]:
            result=evidence_plan(pack,load_observation(EX/obs),unit,binding_path=EX/overlay,capability_path=CAT)
            self.assertTrue(result['catalog_references_validated'])
            self.assertEqual([e['state'] for e in result['evidence']],['true','true','unknown','unknown'])
            self.assertTrue(all(e['capability_dependencies'][-1]['kind']=='composite' for e in result['evidence'][2:]))
            self.assertFalse(result['collection_authorized'])
            self.assertFalse(result['execution_authorized'])

    def test_pinned_catalog_required_and_unpinned_legacy_works(self):
        obs=load_observation(EX/'incomplete-observation.yaml')
        with self.assertRaises(PackError):
            evidence_plan(self.mc,obs,'nr.mc.scg-active-no-data',binding_path=EX/'nr-multiconnectivity-catalog.yaml')
        with self.assertRaises(PackError):
            evidence_plan(self.mc,obs,'nr.mc.scg-active-no-data',binding_path=EX/'nr-multiconnectivity.yaml',capability_path=CAT)
        result=evidence_plan(self.mc,obs,'nr.mc.scg-active-no-data',binding_path=EX/'nr-multiconnectivity.yaml')
        self.assertNotIn('capability_catalog',result)

    def test_catalog_version_capability_identity_and_output(self):
        self.invalid_binding(lambda d:d['capability_catalog'].update(version='0.2.0'))
        self.invalid_binding(lambda d:d['bindings'][0].update(capability_version='0.2.0'))
        self.invalid_binding(lambda d:d['bindings'][0].update(capability_id='synthetic.not_defined'))
        self.invalid_binding(lambda d:d['bindings'][0].update(capability_id='synthetic.bearer_inventory'))
        self.invalid_binding(lambda d:d['bindings'][0].update(metric='wrong.metric'))
        self.invalid_binding(lambda d:d['bindings'][0].update(unit='percent'))

    def test_source_and_scope_exact_match(self):
        self.invalid_binding(lambda d:d['bindings'][0]['source_refs'].pop())
        self.invalid_binding(lambda d:d['bindings'][0]['scope_fields'].pop())
        self.invalid_binding(lambda d:d['bindings'][0]['scope_fields'].append('unapproved_scope'))

    def test_duplicate_source_and_dependency_revision_rejected(self):
        self.invalid_catalog(lambda d:d['sources'].append(d['sources'][0]))
        self.invalid_catalog(lambda d:d['capabilities'].append(d['capabilities'][0]))
        self.invalid_catalog(lambda d:d['capabilities'][0]['sources'][0].update(version='9.0.0'))
        self.invalid_catalog(lambda d:d['capabilities'][-1]['depends_on'][0].update(version='9.0.0'))

    def test_cycle_and_dependency_scope_rejected(self):
        self.invalid_catalog(lambda d:d['capabilities'][-1]['depends_on'].append({'id':d['capabilities'][-1]['id'],'version':'0.1.0'}))
        self.invalid_catalog(lambda d:d['capabilities'][-1]['scope'].pop())
        self.invalid_catalog(lambda d:d['capabilities'][-1]['sources'].pop())

    def test_primitive_composite_and_no_query_fields(self):
        self.invalid_catalog(lambda d:d['capabilities'][0]['outputs'][0].update(type='flag'))
        self.invalid_catalog(lambda d:d['capabilities'][-1].update(depends_on=[]))
        self.invalid_catalog(lambda d:d['sources'][0].update(endpoint='https://example.com'))
        self.invalid_catalog(lambda d:d['capabilities'][0].update(sql='SELECT * FROM private_data'))
        self.invalid_catalog(lambda d:d.update(mode='production'))

    def test_refutation_preserved_with_catalog(self):
        obs=load_observation(EX/'voice-incomplete-observation.yaml')
        obs['metrics']['voice_media_one_way_corroboration']={**obs['metrics']['voice_anomaly_observed'],'value':0}
        result=evidence_plan(self.voice,obs,'ims.voice.media-one-way',binding_path=EX/'ims-voice-catalog.yaml',capability_path=CAT)
        self.assertEqual(result['evidence'][2]['state'],'false')
        self.assertIsNone(result['evidence'][2]['recipe_binding'])
        self.assertNotIn('capability_dependencies',result['evidence'][2])

if __name__=='__main__':
    unittest.main()
