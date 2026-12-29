import unittest
from qos_contract_helpers import QosContract
class RadioQosTests(QosContract,unittest.TestCase):
    release=69
    def test_radio_progress_and_scope(self):
        self.check('shared-resource-pressure','e2',[('sched','shared_resource_pressure_corroboration_granted',[11]*10)])
        self.check('control-opportunity-gap','e1',[('ctrl','control_opportunity_gap_observation_unknown',[1]*10)])
        self.check('ul-demand-grant','e2',[('hproc','ul_demand_grant_corroboration_receiver_success',[11]*10)])
        self.check('drx-first-packet','e2',[('drx','drx_first_packet_corroboration_restored_ms',[1000]*10)])
        self.check('radio-recovery-delay','e3',[('rlc','radio_recovery_delay_discriminator_mode_valid',[0]*10,True)],'refuted')
        self.check('scheduler-format-mix','e2',[('sched','scheduler_format_mix_corroboration_resource_units',[0]*10)])
    def test_lifecycle_and_discard(self):
        self.check('queue-discard','e2',[('pkt','queue_discard_corroboration_independent_drop',[0]*10)])
        self.check('resource-setup-gap','e1',[('core','resource_setup_gap_observation_unresolved',[1]*10)])
        self.check('qos-modification-gap','e2',[('proc','qos_modification_gap_corroboration_policy_verified',[0]*10)])
        self.check('resource-unexpected-release','e3',[('mob','resource_unexpected_release_discriminator_valid_transfer',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
