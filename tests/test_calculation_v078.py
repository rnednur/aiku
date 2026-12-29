import unittest
from copy import deepcopy
from voice_contract_helpers import VoiceContract,StreamContract
class VoiceV078Tests(VoiceContract,StreamContract,unittest.TestCase):
    release=78
    def test_independent_evidence_quality(self):
        s=deepcopy(self.snapshots['positive'])
        def modify(code,field,value=None):
            src=next(x for x in s['sources'] if x['source']['id'].endswith('.'+code))
            row=next(x for x in src['records'] if x['phase']=='current')
            if value is None:row['values'].pop(field)
            else:row['values'][field]['value']=value
        modify('media','voice_silence_dtx_observation_suppressed',[100]*10)
        modify('measurement','voice_cross_domain_ambiguity_corroboration_duplicate_joins',[1]*10)
        modify('survey','voice_device_cohort_discriminator_sampling_bias')
        modify('media','voice_temporal_cluster_observation_adverse_windows',[100]*10)
        r=self.run_case('positive',s)
        states={(x['unit_id'],x['evidence_id']):x['state'] for x in r['traces']}
        for slug,e in [('voice-silence-dtx','e1'),('voice-cross-domain-ambiguity','e2'),('voice-device-cohort','e3'),('voice-temporal-cluster','e1')]:
            self.assertEqual(states[('ims.voice.'+slug,e)],'unknown')
if __name__=='__main__':unittest.main()
