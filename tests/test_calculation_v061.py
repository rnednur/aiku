import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class FirstHarqTests(HarqContract,unittest.TestCase):
    release=61
    def test_initial_partition_and_direction(self):
        self.assertEqual(self.measure('dl-initial-failure','e1','mean_initial_failure_increase'),Fraction(14,25))
        self.check('dl-initial-failure','e1',[('hproc','dl_initial_failure_observation_unknown_outcome',[1]*10)])
        self.check('dl-initial-failure','e2',[('sched','dl_initial_failure_corroboration_scheduled_new',[9]*10)])
        self.assertEqual(self.measure('ul-initial-crc','e1','mean_initial_crc_failure_increase'),Fraction(14,25))
        self.check('ul-initial-crc','e1',[('rf','ul_initial_crc_observation_detected',[0]*10)])
        self.assertEqual(self.trace(self.report('normal-ul'),'dl-initial-failure','e1')['state'],'unknown')
    def test_feedback_not_failure(self):
        self.check('dl-residual-failure','e1',[('hproc','dl_residual_failure_observation_unknown_attempts',[1]*10)])
        self.check('dl-feedback-loss','e3',[('hfb','dl_feedback_loss_discriminator_legitimate_absence',[1]*10,True)],'refuted')
        self.assertEqual(self.measure('dl-feedback-map','symptom','service_adverse_share_change'),0)
        self.assertEqual(self.measure('dl-feedback-map','e2','mean_mapping_reconciliation_share'),Fraction(14,25))
        self.check('dl-feedback-map','e2',[('conf','dl_feedback_map_corroboration_codebook_verified',[0]*10)])
    def test_repeat_identity_and_resource_conservation(self):
        self.assertEqual(self.measure('dl-soft-combining','e1','mean_conditional_recovery_deficit'),Fraction(14,25))
        self.check('dl-process-reuse','e3',[('measurement','dl_process_reuse_discriminator_history_complete',[0]*10)])
        self.assertEqual(self.measure('dl-repeat-overhead','e1','mean_repeat_resource_share'),Fraction(1,2))
        self.check('dl-repeat-overhead','e1',[('budget','dl_repeat_overhead_observation_repeat_prbs',[101]*10)])
if __name__=='__main__':unittest.main()
