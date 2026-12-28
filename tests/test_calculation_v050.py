"""Mobility execution and continuity calculations."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class ExecutionMobilityTests(MobilityContract,unittest.TestCase):
    release=50
    def test_command_and_sync_are_distinct_stages(self):
        self.check('source-command-loss','e1',[('rrc','source_command_loss_observation_command_received',None)])
        self.check('source-command-loss','e3',[('measurement','source_command_loss_discriminator_transaction_complete',[0]*10)])
        self.check('target-sync-failure','e3',[('rach','target_sync_failure_discriminator_access_attempts',[1]*10)])
        self.check('target-sync-failure','e2',[('rf','target_sync_failure_corroboration_target_quality',[12]*10,True)],'refuted')
    def test_rach_stage_conservation_and_mode(self):
        self.assertEqual(self.measure('target-rach-failure','e2','mean_response_gap'),Fraction(4,5))
        self.check('target-rach-failure','e2',[('rach','target_rach_failure_corroboration_message3_count',[2]*10)])
        self.check('target-rach-failure','e2',[('rach','target_rach_failure_corroboration_access_mode','synthetic-two-step')])
        self.check('rach-contention','e2',[('rach','rach_contention_corroboration_collision_count',[11]*10)])
        self.check('rach-contention','e3',[('rf','rach_contention_discriminator_ul_quality',[0]*10,True)],'refuted')
    def test_uplink_power_and_timer(self):
        self.assertEqual(self.expected['target-ul-limited']['direction'],'UL')
        self.assertEqual(self.measure('target-ul-limited','e2','mean_ue_power_margin'),Fraction(13,5))
        self.check('target-ul-limited','e2',[('power','target_ul_limited_corroboration_tx_power',[24]*10)])
        self.check('target-ul-limited','e3',[('rach','target_ul_limited_discriminator_resource_valid',[0]*10,True)],'refuted')
        self.check('t304-expiry','e2',[('mob','t304_expiry_corroboration_expiry_ms',[200]*10)])
        self.check('t304-expiry','e3',[('sync','t304_expiry_discriminator_sync_acquired',None)])
    def test_completion_and_path_switch(self):
        self.check('completion-loss','e1',[('rrc','completion_loss_observation_complete_received',None)])
        self.check('completion-loss','e3',[('paths','completion_loss_discriminator_path_switch_reached',[1]*10)])
        self.check('path-switch-failure','e2',[('paths','path_switch_failure_corroboration_path_established',[1]*10)])
        self.check('path-switch-failure','e3',[('demand','path_switch_failure_discriminator_demand_active',[0]*10,True)],'refuted')
    def test_packet_and_interruption_ledgers(self):
        self.assertEqual(self.measure('forwarding-gap','e1','mean_packet_loss_share'),Fraction(8,25))
        self.check('forwarding-gap','e1',[('flow','forwarding_gap_observation_lost_packets',[0]*10)])
        self.check('forwarding-gap','e2',[('paths','forwarding_gap_corroboration_forwarded_count',[9]*10)])
        self.assertEqual(self.measure('interruption-radio','e1','mean_user_plane_gap'),210)
        self.assertEqual(self.measure('interruption-radio','e2','mean_radio_gap_overlap_share'),Fraction(107,125))
        self.check('interruption-radio','e2',[('proc','interruption_radio_corroboration_radio_end_ms',[0]*10)])
        self.check('interruption-radio','e3',[('demand','interruption_radio_discriminator_demand_active',[0]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
