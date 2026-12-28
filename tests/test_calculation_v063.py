import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class RFHarqTests(HarqContract,unittest.TestCase):
    release=63
    def test_context_and_timing(self):
        self.assertEqual(self.measure('cqi-aging','e1','mean_report_age'),82)
        self.check('cqi-aging','e1',[('sched','cqi_aging_observation_grant_ms',[50]*10)])
        self.check('interference-burst','e1',[('hproc','interference_burst_observation_error_ms',[250]*10,True)],'refuted')
        self.assertEqual(self.measure('weak-signal','e1','mean_desired_signal_deficit'),16)
    def test_size_mix(self):
        self.assertEqual(self.measure('tbs-mix','e1','mean_raw_rate_shift'),Fraction(48,125))
        self.assertEqual(self.measure('tbs-mix','e2','mean_standardized_rate_shift'),0)
        self.check('tbs-mix','e2',[('hproc','tbs_mix_corroboration_first_total',[0]*10)])
        self.check('rv-context','e3',[('measurement','rv_context_discriminator_history_complete',[0]*10)])
    def test_feedback(self):
        self.assertEqual(self.measure('feedback-opportunity','e1','mean_feedback_opportunity_deficit'),Fraction(16,25))
        self.check('feedback-opportunity','e1',[('hfb','feedback_opportunity_observation_used',[11]*10)])
        self.assertEqual(self.measure('uci-multiplexing','symptom','service_adverse_share_change'),0)
        self.check('uci-multiplexing','e3',[('measurement','uci_multiplexing_discriminator_pusch_capture',[0]*10)])
        self.check('pucch-quality','e3',[('hfb','pucch_quality_discriminator_alternate_route',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
