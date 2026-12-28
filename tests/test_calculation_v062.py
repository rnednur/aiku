import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class ULHarqTests(HarqContract,unittest.TestCase):
    release=62
    def test_tx_and_power(self):
        self.assertEqual(self.measure('ul-no-transmission','e1','mean_unconfirmed_opportunity_share'),Fraction(16,25))
        self.check('ul-no-transmission','e1',[('hproc','ul_no_transmission_observation_detected',[5]*10)])
        self.check('ul-no-transmission','e3',[('conf','ul_no_transmission_discriminator_configured_skip',[1]*10,True)],'refuted')
        self.assertEqual(self.measure('ul-power-clipping','e2','mean_requested_power_excess'),Fraction(12,5))
        self.check('ul-power-clipping','e1',[('power','ul_power_clipping_observation_used_dbm',[24]*10)])
    def test_ul_recovery_and_repetition(self):
        self.assertEqual(self.measure('ul-rv-recovery','e1','mean_conditional_recovery_deficit'),Fraction(14,25))
        self.assertEqual(self.measure('ul-grant-repeat','symptom','service_adverse_share_change'),0)
        self.check('ul-grant-repeat','e2',[('sched','ul_grant_repeat_corroboration_skipped',[1]*10)])
        self.check('ul-residual-failure','e3',[('measurement','ul_residual_failure_discriminator_truncated',[1]*10)])
        self.check('ul-interference','e3',[('sync','ul_interference_discriminator_clock_matched',[0]*10)])
    def test_format_selection(self):
        self.assertEqual(self.measure('mcs-aggressive','e1','mean_format_failure_excess'),Fraction(14,25))
        self.check('mcs-aggressive','e2',[('model','mcs_aggressive_corroboration_validated_comparator',[0]*10)])
        self.assertEqual(self.measure('mcs-conservative','e1','mean_efficiency_deficit'),4)
        self.check('mcs-conservative','e3',[('qos','mcs_conservative_discriminator_critical_qos',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
