import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class RecoveryHarqTests(HarqContract,unittest.TestCase):
    release=65
    def test_mode_specific_recovery(self):
        self.assertEqual(self.measure('rlc-max-retx','e1','mean_rlc_retransmission_count'),Fraction(17,5))
        self.check('rlc-max-retx','e1',[('rlc','rlc_max_retx_observation_configured_max',[0]*10)])
        self.assertEqual(self.measure('rlc-um-loss','e1','mean_qualified_um_loss_share'),Fraction(14,25))
        self.check('rlc-um-loss','e1',[('rlc','rlc_um_loss_observation_pending',[1]*10)])
        self.check('rlc-um-loss','e3',[('paths','rlc_um_loss_discriminator_alternate_delivery',[1]*10,True)],'refuted')
    def test_cross_layer_accounting(self):
        self.assertEqual(self.measure('rlc-repeat-overhead','e1','mean_repeat_byte_share'),Fraction(1,2))
        self.check('rlc-repeat-overhead','e1',[('rlc','rlc_repeat_overhead_observation_repeat_bytes',[1001]*10)])
        self.assertEqual(self.measure('pdcp-reorder','e1','mean_pdcp_wait'),122)
        self.check('pdcp-reorder','e1',[('pdcp','pdcp_reorder_observation_missing_seq',[3]*10)])
        self.assertEqual(self.measure('pdcp-duplication','e2','mean_duplicate_transmission_share'),Fraction(16,45))
        self.assertEqual(self.measure('pdcp-duplication','symptom','service_adverse_share_change'),0)
        self.check('pdcp-duplication','e2',[('pdcp','pdcp_duplication_corroboration_duplicate_packets',[11]*10)])
    def test_link_failure_recovery_and_cohorts(self):
        self.check('rlf-t310','e1',[('rlm','rlf_t310_observation_expiry_ms',[150]*10)])
        self.check('rlm-recovered','e1',[('rlm','rlm_recovered_observation_recover_ms',[300]*10)])
        self.check('beam-failure-recovery','e3',[('rlm','beam_failure_recovery_discriminator_rlf',[1]*10,True)],'refuted')
        self.check('mobility-harq','e3',[('measurement','mobility_harq_discriminator_capture_complete',[0]*10)])
        self.check('device-cohort','e2',[('rf','device_cohort_corroboration_independent_eligible',[0]*10)])
        self.check('device-cohort','e3',[('survey','device_cohort_discriminator_selection_qualified',[0]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
