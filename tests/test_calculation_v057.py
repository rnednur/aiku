"""Session, bearer and user-plane establishment contracts."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class SessionEstablishmentTests(ReliabilityContract,unittest.TestCase):
    release=57
    def test_eligibility_and_reject(self):
        self.assertEqual(self.measure('session-eligibility','e1','mean_excess_reject_share'),Fraction(14,25))
        self.check('session-eligibility','e1',[('core','session_eligibility_observation_reference_attempts',[0]*10)])
        self.check('session-eligibility','e3',[('cap','session_eligibility_discriminator_device_matched',[0]*10,True)],'refuted')
        self.check('pdu-session-reject','e3',[('proc','pdu_session_reject_discriminator_resource_started',[1]*10,True)],'refuted')
    def test_response_and_core_dependency(self):
        self.check('pdu-response-missing','e2',[('proc','pdu_response_missing_corroboration_capture_end_ms',[250]*10)])
        self.check('pdu-response-missing','e3',[('measurement','pdu_response_missing_discriminator_inventory_complete',None)])
        self.assertEqual(self.measure('core-transaction-delay','e1','mean_completion_delay'),210)
        self.check('core-transaction-delay','e2',[('dep','core_transaction_delay_corroboration_dep_end_ms',[600]*10)])
        self.check('core-transaction-delay','e3',[('sync','core_transaction_delay_discriminator_clock_error_ms',[20]*10)])
    def test_context_and_session_resources(self):
        self.check('initial-context-failure','e3',[('paths','initial_context_failure_discriminator_session_partial',[1]*10,True)],'refuted')
        self.assertEqual(self.measure('pdu-resource-failure','e1','mean_resource_failure_share'),Fraction(3,5))
        self.check('pdu-resource-failure','e2',[('proc','pdu_resource_failure_corroboration_ran_rejected',[4]*10)])
    def test_qos_partial_is_not_session_failure(self):
        self.assertEqual(self.measure('qos-partial-failure','e1','mean_failed_flow_share'),Fraction(2,5))
        self.check('qos-partial-failure','e3',[('measurement','qos_partial_failure_discriminator_unique_flows',[3]*10)])
        self.check('qos-partial-failure','e3',[('qos','qos_partial_failure_discriminator_intentional_change',[1]*10,True)],'refuted')
    def test_bearer_and_traffic_boundary(self):
        self.check('e1-bearer-failure','e3',[('topo','e1_bearer_failure_discriminator_split',[0]*10,True)],'refuted')
        self.assertEqual(self.measure('drb-config-failure','e2','mean_application_deficit'),Fraction(4,5))
        self.check('drb-config-failure','e2',[('rrc','drb_config_failure_corroboration_applied',[3]*10)])
        self.check('userplane-unreachable','e2',[('flow','userplane_unreachable_corroboration_ul_boundary',[11]*10)])
        self.check('userplane-unreachable','e3',[('app','userplane_unreachable_discriminator_app_limited',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
