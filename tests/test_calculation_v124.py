"""Investigation evidence release 124 contract tests."""
import unittest
from investigation_contract_helpers import InvestigationContract, HistoricalInvestigationContract

class CalculationV124Tests(InvestigationContract, HistoricalInvestigationContract, unittest.TestCase):
    release=124

    def test_final_corpus_coverage(self):
        """Verify every pinned archived definition and exact required route, not a rounded percentage."""
        import json
        from pathlib import Path
        from aiku.core import load_pack
        from aiku.integration import _digest
        from scripts.build_investigation_calculation import ROOT,EX
        summary=json.loads((self.folder/'coverage-summary.json').read_text())
        pins={(p['definition_id'],p['version']):p['digest'] for p in summary['definition_pins']}
        self.assertEqual(len(pins),len(summary['definition_pins']))
        covered=set();calculators=set();found=set()
        folders=sorted(EX.glob('evidence-calculation-v*'),key=lambda p:int(p.name.rsplit('v',1)[1]),reverse=True)
        for folder in folders:
            for filename in folder.glob('definition*.json'):
                definition=json.loads(filename.read_text());key=(definition.get('definition_id'),definition.get('version'))
                if key not in pins or key in found:continue
                self.assertEqual(_digest(definition),pins[key],str(filename));found.add(key)
                for target in definition['targets']:
                    covered.add((target['unit_id'],target['evidence_id']))
                    calculators.add(target['calculator']['id'])
            if found==set(pins):break
        self.assertEqual(found,set(pins))
        required=set();hypotheses=set()
        for directory in (ROOT/'knowledge/packs').iterdir():
            if not (directory/'pack.yaml').is_file():continue
            pack=load_pack(directory)
            for uid,unit in pack.units.items():
                self.assertNotIn(uid,hypotheses);hypotheses.add(uid)
                required.update((uid,e['id']) for e in unit['evidence'] if e['required'])
        self.assertEqual(covered,required)
        self.assertEqual(len(covered),3671)
        self.assertEqual(len(hypotheses),914)
        self.assertEqual(len(calculators),summary['distinct_calculator_ids'])
        self.assertEqual(len(summary['domains']),16)
        self.assertTrue(all(x['required_routes']==x['implemented_routes'] and x['complete_hypotheses']==x['hypotheses'] for x in summary['domains']))
