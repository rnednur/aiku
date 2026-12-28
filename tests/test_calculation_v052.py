"""Idle, inter-system, conditional and secondary-leg calculation contracts."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class MultiSystemMobilityTests(MobilityContract,unittest.TestCase):
    release=52
    def test_idle_eligibility_and_dwell(self):
        self.assertEqual(self.measure('idle-reselection','e2','mean_qualified_dwell'),300)
        self.check('idle-reselection','e2',[('mevent','idle_reselection_corroboration_condition_end_ms',[50]*10)])
        self.check('idle-interfreq','e3',[('rrc','idle_interfreq_discriminator_connected_gap',[1]*10,True)],'refuted')
        self.check('idle-interfreq','e2',[('mevent','idle_interfreq_corroboration_observed',[11]*10)])
    def test_frequency_and_rat_stages(self):
        self.assertEqual(self.measure('interfreq-execution','e2','mean_acquisition_deficit'),Fraction(4,5))
        self.check('interfreq-execution','e2',[('rach','interfreq_execution_corroboration_access_ok',[2]*10)])
        self.check('interrat-measurement','e1',[('topo','interrat_measurement_observation_target_rat','synthetic-nr',True)],'refuted')
        self.check('interrat-procedure','e3',[('proc','interrat_procedure_discriminator_redirect_count',[1]*10)])
    def test_capability_cohort_and_control(self):
        self.assertEqual(self.measure('capability-mismatch','e1','mean_cohort_completion_deficit'),Fraction(14,25))
        self.check('capability-mismatch','e2',[('cap','capability_mismatch_corroboration_supported_features',[3]*10)])
        self.check('capability-mismatch','e3',[('demand','capability_mismatch_discriminator_peer_offered',[1]*10,True)],'refuted')
    def test_conditional_state_machine(self):
        self.check('conditional-no-execution','e2',[('mevent','conditional_no_execution_corroboration_condition_met',[0]*10)])
        self.check('conditional-no-execution','e3',[('rrc','conditional_no_execution_discriminator_removed',[1]*10)])
        self.check('conditional-execution-failure','e2',[('proc','conditional_execution_failure_corroboration_capture_end_ms',[200]*10)])
        self.check('conditional-execution-failure','e3',[('mevent','conditional_execution_failure_discriminator_candidate_valid',[0]*10,True)],'refuted')
    def test_secondary_not_master_leg(self):
        self.check('scg-change-failure','e2',[('paths','scg_change_failure_corroboration_secondary_leg','synthetic-master-leg')])
        self.check('scg-recovery','e2',[('flow','scg_recovery_corroboration_secondary_delivered',[9]*10)])
        self.check('scg-recovery','e3',[('conf','scg_recovery_discriminator_energy_release',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
