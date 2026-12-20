import copy
import json
import unittest
from importlib.resources import files
from pathlib import Path

from aiku.catalog import build_catalog, load_catalog, ontology, resolve_parameter, traverse
from aiku.core import PackError, load_observation, load_pack, read_yaml

ROOT = Path(__file__).resolve().parents[1] / 'examples'
PARAM = 'ran.interference.coordination'
START = f'parameter:{PARAM}'


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.pack = load_pack(ROOT / 'packs/demo-ran')
        self.path = ROOT / 'catalogs/demo-ran.yaml'
        self.data = read_yaml(self.path)
        self.context = load_observation(ROOT / 'observation.yaml')['context']
        self.catalog = load_catalog(self.path, self.pack)

    def test_catalog_fixture(self):
        self.assertEqual(len(self.catalog.data['parameters']), 3)
        self.assertEqual(len(self.catalog.data['metrics']), 9)
        self.assertEqual(len(self.catalog.nodes), 21)
        self.assertEqual(len(self.catalog.edges), 34)

    def test_ontology_schema_agree(self):
        schema = json.loads(files('aiku').joinpath('schemas','catalog.schema.json').read_text())
        allowed = schema['properties']['relationships']['items']['properties']['type']['enum']
        self.assertEqual(set(allowed), {k for k,v in ontology()['relationship_types'].items() if v['origin']=='declared'})
        self.assertEqual(len(ontology()['knowledge_types']),7)

    def test_wrong_pack_version(self):
        self.data['pack']['version']='0.1.1'
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_missing_duplicate_unknown_bindings(self):
        for change in ('missing','duplicate','unknown'):
            with self.subTest(change=change):
                data=copy.deepcopy(self.data)
                if change=='missing': data['bindings'].pop()
                elif change=='duplicate': data['bindings'].append(data['bindings'][0].copy())
                else: data['bindings'][0]['canonical_parameter_id']='missing'
                with self.assertRaises(PackError): build_catalog(data,self.pack)

    def test_metric_unit_mismatch(self):
        self.data['metrics'][0]['unit']='Mbps'
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_unregistered_metric(self):
        self.data['metrics'].pop(0)
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_invalid_range(self):
        self.data['parameters'][2]['value_contract']['minimum']=2
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_identity_mapping_must_preserve_contract(self):
        self.data['parameters'][0]['mappings'][0]['native_value_contract']={'type':'boolean'}
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_resolve_exact_release_context(self):
        r=resolve_parameter(self.catalog,PARAM,self.context)
        self.assertEqual(r['status'],'resolved')
        self.assertEqual(r['mapping']['native_identifier'],'demoCoordinationMode')
        self.assertFalse(r['execution_authorized'])
        self.assertEqual(resolve_parameter(self.catalog,PARAM,{**self.context,'software':'2.0'})['status'],'incompatible_pack')

    def test_mapping_unknown_for_supported_pack(self):
        self.data['parameters'][0]['mappings'][0]['selector']['software']='>=1.5,<2.0'
        catalog=build_catalog(self.data,self.pack)
        self.assertEqual(resolve_parameter(catalog,PARAM,self.context)['status'],'unmapped')

    def test_ambiguous_mapping(self):
        dupe=copy.deepcopy(self.data['parameters'][0]['mappings'][0]);dupe['id']='ambiguous.mapping'
        self.data['parameters'][0]['mappings'].append(dupe)
        catalog=build_catalog(self.data,self.pack)
        r=resolve_parameter(catalog,PARAM,self.context)
        self.assertEqual(r['status'],'ambiguous')
        self.assertIsNone(r['mapping'])

    def test_reverse_ambiguity(self):
        a=self.data['parameters'][0]['mappings'][0]
        b=self.data['parameters'][1]['mappings'][0]
        b.update(managed_object=a['managed_object'],native_identifier=a['native_identifier'])
        r=resolve_parameter(build_catalog(self.data,self.pack),PARAM,self.context)
        self.assertEqual(r['status'],'ambiguous_native_identity')
        self.assertIsNone(r['mapping'])

    def test_reference_only_mapping(self):
        m=self.data['parameters'][0]['mappings'][0]
        m['mapping_kind']='reference_only'; m['native_value_contract']={'type':'boolean'}
        r=resolve_parameter(build_catalog(self.data,self.pack),PARAM,self.context)
        self.assertEqual(r['status'],'reference_only'); self.assertFalse(r['execution_authorized'])

    def test_edge_endpoint_types(self):
        self.data['relationships'][0]['source']='metric:dl_sinr'
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_edge_dangling_reference(self):
        self.data['relationships'][0]['target']='metric:unknown'
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_causal_claim_not_promoted(self):
        self.data['relationships'][0]['assertion_kind']='validated_causal_effect'
        with self.assertRaises(PackError): build_catalog(self.data,self.pack)

    def test_graph_traversal(self):
        r=traverse(self.catalog,START,self.context,2)
        self.assertIn('parameter:ran.neighbor.policy',r['nodes'])
        self.assertIn('hypothesis:ran.interference.001',r['nodes'])
        self.assertTrue(any(e.get('assertion_kind')=='hypothesized_effect' for e in r['edges']))
        self.assertFalse(r['causal_inference_performed']); self.assertFalse(r['execution_authorized'])
        self.assertTrue(all(n['distance']<=2 for n in r['nodes'].values()))
        self.assertEqual(len(traverse(self.catalog,START,self.context,0)['nodes']),1)

    def test_graph_context_filter(self):
        self.data['relationships'][0]['compatibility'][0]['software']='>=1.5,<2.0'
        r=traverse(build_catalog(self.data,self.pack),START,self.context,2)
        self.assertNotIn('catalog/coordination-sinr',[e['id'] for e in r['edges']])
        self.assertEqual(traverse(self.catalog,START,{**self.context,'technology':'LTE'})['nodes'],{})

    def test_graph_does_not_include_deprecated_unit(self):
        self.pack.units['ran.interference.001']['status']='deprecated'
        r=traverse(build_catalog(self.data,self.pack),START,self.context,3)
        self.assertNotIn('hypothesis:ran.interference.001',r['nodes'])
        self.assertFalse(any(e.get('unit_id')=='ran.interference.001' for e in r['edges']))

if __name__=='__main__': unittest.main()
