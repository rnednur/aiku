"""Retainability and shared dependency evidence, including benign release discrepancies."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class RetainabilityTests(ReliabilityContract,unittest.TestCase):
    release=58
    def test_intentional_vs_abnormal_release(self):
        self.assertEqual(self.measure('intentional-release','e1','mean_release_share_increase'),Fraction(14,25))
        self.assertEqual(self.measure('intentional-release','symptom','service_adverse_share_change'),0)
        self.check('intentional-release','e2',[('service','intentional_release_corroboration_restored',[3]*10)])
        self.check('abnormal-ue-release','e3',[('mob','abnormal_ue_release_discriminator_planned_mobility',[1]*10,True)],'refuted')
        self.check('abnormal-session-release','e3',[('conf','abnormal_session_release_discriminator_planned_release',[1]*10,True)],'refuted')
    def test_rlc_and_recovery_stage(self):
        self.check('radio-delivery-exhaustion','e1',[('rlc','radio_delivery_exhaustion_observation_retransmissions',[2]*10)])
        self.check('radio-delivery-exhaustion','e3',[('rlm','radio_delivery_exhaustion_discriminator_unrelated_rlf',[1]*10,True)],'refuted')
        self.check('rrc-recovery-failure','e1',[('rrc','rrc_recovery_failure_observation_deadline_ms',[110]*10)])
        self.check('rrc-recovery-failure','e3',[('measurement','rrc_recovery_failure_discriminator_inventory_complete',None)])
    def test_association_exposure(self):
        self.assertEqual(self.measure('ng-association-gap','e1','mean_association_excess_impairment'),Fraction(14,25))
        self.check('ng-association-gap','e1',[('service','ng_association_gap_observation_control_affected',[11]*10)])
        self.check('ng-association-gap','e3',[('conf','ng_association_gap_discriminator_planned',[1]*10,True)],'refuted')
        self.check('f1-association-loss','e3',[('asset','f1_association_loss_discriminator_power_event',[1]*10,True)],'refuted')
        self.check('e1-association-loss','e3',[('paths','e1_association_loss_discriminator_independent_tunnel_loss',[1]*10,True)],'refuted')
    def test_recurrent_distinct_cycles(self):
        self.assertEqual(self.measure('recurrent-bearer-recovery','e2','mean_distinct_recovery_cycles'),Fraction(13,5))
        self.check('recurrent-bearer-recovery','e3',[('measurement','recurrent_bearer_recovery_discriminator_unique_events',[1]*10)])
        self.check('recurrent-bearer-recovery','e3',[('demand','recurrent_bearer_recovery_discriminator_active_demand',[0]*10,True)],'refuted')
    def test_release_denominator(self):
        self.assertEqual(self.measure('release-denominator','e2','mean_reported_minus_recomputed_share'),Fraction(6,25))
        self.assertEqual(self.measure('release-denominator','symptom','service_adverse_share_change'),0)
        self.check('release-denominator','e2',[('measurement','release_denominator_corroboration_reported_denominator',[0]*10)])
        self.check('release-denominator','e3',[('service','release_denominator_discriminator_service_failed',[8]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
