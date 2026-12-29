import unittest
from qos_contract_helpers import QosContract
class PacketQosTests(QosContract,unittest.TestCase):
    release=70
    def test_packet_outcomes(self):
        self.check('qos-mobility-gap','e1',[('mob','qos_mobility_gap_observation_mobility_verified',[0]*10)])
        self.check('radio-packet-loss','e1',[('pkt','radio_packet_loss_observation_unknown',[1]*10)])
        self.check('late-delivery','e2',[('app','late_delivery_corroboration_endpoint_matched',[0]*10)])
        self.check('pdcp-reorder-delay','e2',[('rlc','pdcp_reorder_delay_corroboration_rlc_end_ms',[10000]*10)])
        self.check('duplication-overcount','e1',[('pdcp','duplication_overcount_observation_duplicate',[0]*10)])
    def test_path_and_deadline_scope(self):
        self.check('first-packet-service-gap','e2',[('pkt','first_packet_service_gap_corroboration_unresolved',[1]*10)])
        self.check('pdb-scope','e3',[('qclass','pdb_scope_discriminator_operator_sla',[1]*10,True)],'refuted')
        self.check('path-delay-split','e3',[('sync','path_delay_split_discriminator_clock_error_ms',[100]*10)])
        self.check('transport-class-treatment','e3',[('qclass','transport_class_treatment_discriminator_intended_remark',[1]*10,True)],'refuted')
        self.check('upf-rule-mismatch','e3',[('upf','upf_rule_mismatch_discriminator_intentional_gate',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
