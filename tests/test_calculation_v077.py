import unittest
from copy import deepcopy
from fractions import Fraction
from voice_contract_helpers import VoiceContract,StreamContract
class VoiceV077Tests(VoiceContract,StreamContract,unittest.TestCase):
    release=77
    def test_setup_delay_weighting_distinguishes_real_degradation(self):
        report=self.run_case('positive')
        trace=next(t for t in report['traces'] if (t['unit_id'],t['evidence_id'])==('ims.voice.setup-delay-mix','e2'))
        metrics=trace['measurements']['per_bin'][0]
        self.assertEqual(Fraction(metrics['mean_raw_delay_delta']['numerator'],metrics['mean_raw_delay_delta']['denominator']),Fraction(128,5))
        self.assertEqual(metrics['mean_standardized_delay_delta']['numerator'],0)
        s=deepcopy(self.snapshots['positive']);src=next(x for x in s['sources'] if x['source']['id'].endswith('.ims'))
        for row in src['records']:
            if row['phase']!='current':continue
            for op in ('setup_delay_mix_observation','setup_delay_mix_corroboration'):
                row['values'][op+'_first_sum']['value']=[1000]*8+[1000]*2
                row['values'][op+'_second_sum']['value']=[23400]*8+[9000]*2
        r=self.run_case('positive',s)
        t=next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('ims.voice.setup-delay-mix','e2'))
        self.assertEqual(t['state'],'refuted')
if __name__=='__main__':unittest.main()
