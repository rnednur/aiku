"""Chronic fault, alarm lifecycle, silent degradation and recovery intelligence."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class ChronicFaultTests(ReliabilityContract,unittest.TestCase):
    release=59
    def test_service_loss_scope(self):
        self.assertEqual(self.measure('cell-service-loss','e1','mean_service_failure_increase'),Fraction(18,25))
        self.check('cell-service-loss','e3',[('demand','cell_service_loss_discriminator_active_demand',[0]*10,True)],'refuted')
        self.assertEqual(self.measure('partial-site-loss','e1','mean_unavailable_resource_share'),Fraction(2,5))
        self.check('partial-site-loss','e2',[('mob','partial_site_loss_corroboration_migrated',[11]*10)])
        self.check('shared-dependency-failure','e2',[('dep','shared_dependency_failure_corroboration_dependent_affected',[9]*10)])
    def test_alarm_episode_counting(self):
        self.assertEqual(self.measure('alarm-heavy-service','e1','mean_distinct_alarm_episode_increase'),Fraction(8,25))
        self.check('alarm-heavy-service','e2',[('measurement','alarm_heavy_service_corroboration_inventory_complete',None)])
        self.assertEqual(self.measure('alarm-flapping','e1','mean_genuine_raise_clear_cycles'),Fraction(13,5))
        self.check('alarm-flapping','e1',[('alarms','alarm_flapping_observation_final_active',[1]*10)])
        self.check('alarm-flapping','e2',[('availability','alarm_flapping_corroboration_aligned_transitions',[7]*10)])
    def test_alarm_artifact_not_real_service_loss(self):
        self.assertEqual(self.measure('alarm-artifact','symptom','service_adverse_share_change'),0)
        self.assertEqual(self.measure('alarm-artifact','e2','mean_nontransition_notifications'),Fraction(24,5))
        self.check('alarm-artifact','e3',[('availability','alarm_artifact_discriminator_independent_transitions',[2]*10,True)],'refuted')
        self.check('alarm-artifact','e3',[('measurement','alarm_artifact_discriminator_inventory_complete',[0]*10)])
    def test_silent_degradation_requires_alarm_and_service_visibility(self):
        self.assertEqual(self.measure('silent-degradation','e2','mean_independent_failure_increase'),Fraction(14,25))
        self.check('silent-degradation','e1',[('alarms','silent_degradation_observation_feed_complete',None)])
        self.check('silent-degradation','e2',[('measurement','silent_degradation_corroboration_independent_eligible',[0]*10)])
        self.check('silent-degradation','e3',[('demand','silent_degradation_discriminator_demand_matched',[0]*10,True)],'refuted')
    def test_chronic_and_intermittent(self):
        self.assertEqual(self.measure('chronic-degradation','e1','mean_historical_adverse_window_share'),Fraction(7,10))
        self.check('chronic-degradation','e3',[('measurement','chronic_degradation_discriminator_observed_windows',[5]*10)])
        self.check('intermittent-fault','e1',[('availability','intermittent_fault_observation_second_start_ms',[120]*10)])
        self.check('intermittent-fault','e3',[('conf','intermittent_fault_discriminator_planned',[1]*10,True)],'refuted')
    def test_clear_is_not_restored_service(self):
        self.assertEqual(self.measure('recovery-not-restored','e1','mean_post_restore_failure_increase'),Fraction(14,25))
        self.check('recovery-not-restored','e1',[('service','recovery_not_restored_observation_probe_ms',[150]*10)])
        self.check('recovery-not-restored','e2',[('core','recovery_not_restored_corroboration_session_success',[11]*10)])
        self.check('recovery-not-restored','e3',[('measurement','recovery_not_restored_discriminator_unrelated_fault',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
