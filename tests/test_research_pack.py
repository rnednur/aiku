import copy
from pathlib import Path
import tempfile
import shutil
import unittest
import yaml
from aiku.core import PackError, load_pack, load_observation, assess, search

ROOT=Path(__file__).resolve().parents[1]/'knowledge/packs/nr-dl-throughput'

class PublicResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack=load_pack(ROOT)
        cls.obs=load_observation(ROOT/'example-observation.yaml')

    def setUp(self):
        self.obs=copy.deepcopy(self.__class__.obs)

    def test_corpus(self):
        self.assertEqual(len(self.pack.units),34)
        self.assertEqual(len(self.pack.manifest['sources']),12)
        self.assertEqual(len(self.pack.manifest['metric_registry']),78)
        for uid,unit in self.pack.units.items():
            with self.subTest(uid=uid):
                self.assertEqual(unit['status'],'draft')
                self.assertGreaterEqual(len(unit['competing_hypotheses']),2)
                self.assertGreaterEqual(len(unit['evidence']),3)
                self.assertTrue(unit['provenance'])
                self.assertTrue(all(i['predicted_effects']==[] for i in unit['interventions']))

    def test_technology_generic_retrieval(self):
        self.obs['context'].update(vendor='unmapped-vendor',product='unmapped-product',software='7.2.0')
        result=search(self.pack,self.obs,5)
        self.assertEqual(result[0]['unit_id'],'nr.dl.interference')
        self.assertEqual(result[0]['knowledge_status'],'unvalidated_public_research')
        self.assertTrue(result[0]['research_sources'][0]['url'].startswith('https://'))
        self.obs['context']['technology']='LTE'
        self.assertEqual(search(self.pack,self.obs),[])

    def test_generic_symptom_alone_abstains(self):
        self.obs['metrics']={'dl_throughput_below_baseline':self.obs['metrics']['dl_throughput_below_baseline']}
        self.assertEqual(search(self.pack,self.obs),[])

    def test_draft_stays_blocked_with_all_evidence(self):
        result=assess(self.pack,self.obs,'nr.dl.interference')
        self.assertTrue(all(e['state']=='true' for e in result['evidence']))
        self.assertTrue(all(g['state']==g['expected'] for g in result['interventions'][0]['gates']))
        self.assertEqual(result['interventions'][0]['status'],'blocked')
        self.assertIn('Unit is not reviewed',result['interventions'][0]['block_reasons'])
        self.assertFalse(result['execution_authorized'])
        self.assertEqual(result['research_notes']['hypothesis_status'],'engineering_hypothesis_unvalidated')

    def test_missing_evidence_unknown(self):
        del self.obs['metrics']['neighbor_load_correlation']
        result=assess(self.pack,self.obs,'nr.dl.interference')
        self.assertIn('unknown',[x['state'] for x in result['evidence']])
        self.assertEqual(result['interventions'][0]['status'],'blocked')

    def test_nonbinary_flag_is_unknown(self):
        self.obs['metrics']['neighbor_load_correlation']['value']=2
        result=assess(self.pack,self.obs,'nr.dl.interference')
        evidence=next(e for e in result['evidence'] if e['metric']=='neighbor_load_correlation')
        self.assertEqual(evidence['state'],'unknown')
        self.assertEqual(evidence['reason'],'invalid normalized flag')

    def test_invalid_public_records(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'pack';shutil.copytree(ROOT,root)
            file=root/'units/interference.yaml';original=yaml.safe_load(file.read_text())
            for kind in ('source','metric','status','effect','old_schema'):
                with self.subTest(kind=kind):
                    d=copy.deepcopy(original)
                    if kind=='source': d['provenance'][0]['source_id']='unknown'
                    elif kind=='metric': d['fingerprint'][0]['metric']='unknown'
                    elif kind=='status': d['status']='reviewed'
                    elif kind=='effect': d['interventions'][0]['predicted_effects']=[{'metric':'x','direction':'increase'}]
                    elif kind=='old_schema': d['schema_version']='0.1'
                    file.write_text(yaml.safe_dump(d))
                    with self.assertRaises(PackError): load_pack(root)

if __name__=='__main__':unittest.main()
