"""Qualified handover and recovery evidence."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class RecoveryMobilityTests(MobilityContract,unittest.TestCase):
    release=51
    def test_late_and_early_are_time_ordered(self):
        self.assertEqual(self.measure('late-handover','e2','mean_report_to_failure'),100)
        self.check('late-handover','e2',[('mob','late_handover_corroboration_failure_ms',[50]*10)])
        self.check('early-handover','e1',[('rrc','early_handover_observation_recovery_cell','synthetic-other-cell',True)],'refuted')
        self.check('early-handover','e1',[('rrc','early_handover_observation_recovery_ms',[50]*10)])
    def test_identity_and_residence(self):
        self.check('wrong-target','e2',[('topo','wrong_target_corroboration_third_cell','synthetic-source-cell')])
        self.assertEqual(self.measure('ping-pong','e1','mean_residence'),120)
        self.check('ping-pong','e1',[('mob','ping_pong_observation_return_ms',[50]*10)])
        self.check('ping-pong','e3',[('spatial','ping_pong_discriminator_reverse_travel',[1]*10,True)],'refuted')
    def test_dominance_independent_opportunities(self):
        self.check('dominance-oscillation','e2',[('survey','dominance_oscillation_corroboration_opportunities',[3]*10)])
        self.check('dominance-oscillation','e2',[('survey','dominance_oscillation_corroboration_independent_crossings',[0]*10,True)],'refuted')
    def test_link_failure_mechanisms(self):
        self.check('rlf-downlink','e2',[('rlm','rlf_downlink_corroboration_expiry_ms',[150]*10)])
        self.assertEqual(self.expected['rlf-ul-access']['direction'],'UL')
        self.assertEqual(self.measure('rlf-ul-access','e2','mean_power_margin'),Fraction(13,5))
        self.check('rlf-ul-access','e3',[('rlm','rlf_ul_access_discriminator_dl_rlm_expired',[1]*10,True)],'refuted')
        self.check('rlf-beam','e2',[('beam','rlf_beam_corroboration_bfr_success',[2]*10)])
    def test_recovery_and_unobserved_alternatives(self):
        self.check('reestablishment-failure','e3',[('measurement','reestablishment_failure_discriminator_capture_verified',[0]*10)])
        self.check('rlf-no-viable-neighbor','e1',[('mevent','rlf_no_viable_neighbor_observation_measured_candidates',[3]*10)])
        self.check('rlf-no-viable-neighbor','e3',[('measurement','rlf_no_viable_neighbor_discriminator_coverage_complete',None)])
if __name__=='__main__':unittest.main()
