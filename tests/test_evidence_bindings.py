import copy
import json
from pathlib import Path
import tempfile
import unittest

from aiku.core import PackError, load_observation, load_pack
from aiku.evidence_bindings import evidence_plan, load_bindings
from aiku.core import read_yaml

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'knowledge/packs/nr-multiconnectivity'
EXAMPLES = ROOT / 'examples/evidence-bindings'
BINDINGS = EXAMPLES / 'nr-multiconnectivity.yaml'
UID = 'nr.mc.scg-active-no-data'

class EvidenceBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(PACK)
        cls.obs = load_observation(EXAMPLES / 'incomplete-observation.yaml')
        cls.overlay = read_yaml(BINDINGS)

    def plan(self, obs=None, unit=UID, path=BINDINGS):
        return evidence_plan(self.pack, obs or self.obs, unit, binding_path=path)

    def invalid(self, change):
        overlay = copy.deepcopy(self.overlay)
        change(overlay)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'bindings.json'
            path.write_text(json.dumps(overlay))
            with self.assertRaises(PackError):
                load_bindings(path,self.pack)

    def test_plan_resolves_only_missing_evidence(self):
        result=self.plan()
        self.assertEqual(result['unit_revision'],'0.10.0')
        self.assertEqual(result['binding_version'],'0.1.0')
        self.assertEqual([e['state'] for e in result['evidence']],['true','true','unknown','unknown'])
        self.assertEqual([e['disposition'] for e in result['evidence']],['already_evaluated','already_evaluated','bound_unknown','bound_unknown'])
        self.assertIsNone(result['evidence'][0]['recipe_binding'])
        self.assertEqual(result['evidence'][2]['recipe_binding']['capability_id'],'synthetic.correlate_leg_service')
        self.assertFalse(result['collection_authorized'])
        self.assertFalse(result['execution_authorized'])
        self.assertNotIn('mc_scg_active_no_data_corroboration',self.obs['metrics'])

    def test_refutation_is_not_a_retry_request(self):
        obs=copy.deepcopy(self.obs)
        obs['metrics']['mc_scg_active_no_data_corroboration']={**obs['metrics']['mc_anomaly_observed'],'value':0}
        result=self.plan(obs)
        self.assertEqual(result['evidence'][2]['state'],'false')
        self.assertEqual(result['evidence'][2]['disposition'],'already_evaluated')
        self.assertIsNone(result['evidence'][2]['recipe_binding'])

    def test_stale_and_unbound_unknown_preserved(self):
        obs=copy.deepcopy(self.obs)
        del obs['metrics']['mc_anomaly_observed']
        sample={**obs['metrics']['mc_scg_active_no_data_observation'],'observed_at':'2026-12-20T00:00:00Z'}
        obs['metrics']['mc_scg_active_no_data_corroboration']=sample
        result=self.plan(obs)
        self.assertEqual(result['evidence'][0]['disposition'],'unbound_unknown')
        self.assertEqual(result['evidence'][2]['reason'],'stale observation')
        self.assertEqual(result['evidence'][2]['disposition'],'bound_unknown')

    def test_no_binding_for_incompatible_context(self):
        obs=copy.deepcopy(self.obs)
        obs['context']['technology']='LTE'
        result=self.plan(obs)
        self.assertFalse(result['applicable'])
        self.assertTrue(all(e['recipe_binding'] is None for e in result['evidence']))
        self.assertFalse(result['collection_authorized'])

    def test_completed_fixture_has_no_requests_and_remains_nonexecuting(self):
        result=self.plan(load_observation(PACK/'example-observation.yaml'))
        self.assertTrue(all(e['state']=='true' and e['recipe_binding'] is None for e in result['evidence']))
        self.assertFalse(result['collection_authorized'])
        self.assertFalse(result['execution_authorized'])

    def test_exact_version_and_unit_identity(self):
        self.invalid(lambda x:x.update(pack_version='0.9.0'))
        self.invalid(lambda x:x.update(pack_id='another.pack'))
        self.invalid(lambda x:x['bindings'][0].update(unit_revision='0.9.0'))
        self.invalid(lambda x:x['bindings'][0].update(unit_id='not.a.unit'))

    def test_unknown_metric_unit_duplicate_and_policy_gate_rejected(self):
        self.invalid(lambda x:x['bindings'][0].update(metric='wrong.metric'))
        self.invalid(lambda x:x['bindings'][0].update(unit='percent'))
        self.invalid(lambda x:x['bindings'][0].update(evidence_id='authorized'))
        self.invalid(lambda x:x['bindings'].append(x['bindings'][0]))

    def test_no_query_injection_or_production_mode(self):
        self.invalid(lambda x:x['bindings'][0].update(sql='SELECT * FROM private_data'))
        self.invalid(lambda x:x['bindings'][0].update(capability_id='https://example.com/live'))
        self.invalid(lambda x:x.update(mode='production'))
        obs=copy.deepcopy(self.obs);obs['mode']='production'
        with self.assertRaises(PackError):
            self.plan(obs)

if __name__ == '__main__':
    unittest.main()
