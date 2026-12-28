"""Initial access stage separation and fail-closed reliability contracts."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class InitialAccessTests(ReliabilityContract,unittest.TestCase):
    release=54
    def test_intent_and_eligible_scope(self):
        self.assertEqual(self.measure('cell-barred','e1','mean_access_intent_deficit'),Fraction(4,5))
        self.check('cell-barred','e1',[('access','cell_barred_observation_intent',[0]*10)])
        self.check('cell-barred','e1',[('access','cell_barred_observation_sample_id',[1]*10)])
        self.check('cell-barred','e3',[('conf','cell_barred_discriminator_intentional',[1]*10,True)],'refuted')
        self.check('uac-deferral','e3',[('demand','uac_deferral_discriminator_demand_active',[0]*10,True)],'refuted')
    def test_system_information_capture(self):
        self.check('system-information-gap','e3',[('measurement','system_information_gap_discriminator_inventory_complete',[0]*10)])
        self.check('system-information-gap','e3',[('conf','system_information_gap_discriminator_si_mode','synthetic-on-demand',True)],'refuted')
    def test_four_step_stage_conservation(self):
        self.assertEqual(self.expected['preamble-undetected']['direction'],'UL')
        self.assertEqual(self.measure('preamble-undetected','e1','mean_detection_deficit'),Fraction(4,5))
        self.check('preamble-undetected','e2',[('rach','preamble_undetected_corroboration_detected',[3]*10)])
        self.check('response-undelivered','e2',[('ctrl','response_undelivered_corroboration_scheduled',[1]*10)])
        self.check('msg3-incomplete','e3',[('rach','msg3_incomplete_discriminator_resolved',[2]*10)])
        self.check('contention-unresolved','e3',[('topo','contention_unresolved_discriminator_identity_matched',[0]*10,True)],'refuted')
    def test_two_step_and_fallback(self):
        self.check('two-step-incomplete','e1',[('rach','two_step_incomplete_observation_mode','synthetic-four-step')])
        self.check('two-step-incomplete','e2',[('rach','two_step_incomplete_corroboration_failed',[3]*10)])
        self.check('two-step-incomplete','e3',[('measurement','two_step_incomplete_discriminator_inventory_complete',None)])
    def test_rrc_explicit_reject_and_missing_request(self):
        self.check('rrc-request-unseen','e3',[('access','rrc_request_unseen_discriminator_deferred',[1]*10,True)],'refuted')
        self.check('rrc-reject','e2',[('admission','rrc_reject_corroboration_resource_available',[0]*10)])
        self.assertEqual(self.measure('rrc-reject','e2','mean_resource_occupancy'),Fraction(43,50))
if __name__=='__main__':unittest.main()
