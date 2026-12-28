"""RRC, paging, security and F1 accessibility stage contracts."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class RRCContextTests(ReliabilityContract,unittest.TestCase):
    release=55
    def test_setup_and_complete_separate(self):
        self.assertEqual(self.measure('rrc-setup-undelivered','e2','mean_dl_delivery_deficit'),Fraction(4,5))
        self.check('rrc-setup-undelivered','e2',[('ctrl','rrc_setup_undelivered_corroboration_dl_decoded',[3]*10)])
        self.check('rrc-complete-missing','e2',[('transport','rrc_complete_missing_corroboration_transport_delivered',[1]*10)])
        self.check('rrc-complete-missing','e3',[('core','rrc_complete_missing_discriminator_nas_started',[1]*10,True)],'refuted')
    def test_actual_applicable_timers(self):
        self.assertEqual(self.measure('rrc-setup-timeout','e1','mean_timer_duration'),200)
        self.check('rrc-setup-timeout','e1',[('rrc','rrc_setup_timeout_observation_expiry_ms',[250]*10)])
        self.check('rrc-setup-timeout','e3',[('access','rrc_setup_timeout_discriminator_deferred',[1]*10,True)],'refuted')
        self.check('resume-timeout','e2',[('proc','resume_timeout_corroboration_response_sent',[0]*10)])
    def test_resume_outcomes(self):
        self.check('resume-reject','e2',[('admission','resume_reject_corroboration_resource_used',[11]*10)])
        self.assertEqual(self.measure('resume-fallback','e3','mean_service_delivery_deficit'),Fraction(4,5))
        self.check('resume-fallback','e3',[('service','resume_fallback_discriminator_delivered',[10]*10,True)],'refuted')
    def test_idle_inactive_paging_scope(self):
        self.check('idle-paging-gap','e2',[('proc','idle_paging_gap_corroboration_ngap_paging',[1]*10)])
        self.check('idle-paging-gap','e3',[('mob','idle_paging_gap_discriminator_ue_departed',[1]*10,True)],'refuted')
        self.check('inactive-paging-gap','e2',[('drx','inactive_paging_gap_corroboration_monitored',[3]*10)])
        self.check('inactive-paging-gap','e3',[('core','inactive_paging_gap_discriminator_core_idle_page',[1]*10,True)],'refuted')
    def test_security_and_f1_applicability(self):
        self.check('as-security-failure','e2',[('cap','as_security_failure_corroboration_supported_features',[3]*10)])
        self.check('as-security-failure','e3',[('core','as_security_failure_discriminator_nas_security_failure',[1]*10,True)],'refuted')
        self.check('f1-context-failure','e3',[('topo','f1_context_failure_discriminator_split',[0]*10,True)],'refuted')
        self.check('f1-context-failure','e3',[('measurement','f1_context_failure_discriminator_inventory_complete',None)])
if __name__=='__main__':unittest.main()
