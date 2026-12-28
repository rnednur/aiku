"""Qualified 5GS NAS and registration stage accounting."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract
class NASAccessTests(ReliabilityContract,unittest.TestCase):
    release=56
    def test_receipt_and_identity(self):
        self.check('nas-delivery-gap','e2',[('proc','nas_delivery_gap_corroboration_ngap_sent',[0]*10)])
        self.check('nas-delivery-gap','e3',[('measurement','nas_delivery_gap_discriminator_inventory_complete',[0]*10)])
        self.check('identity-procedure-gap','e2',[('proc','identity_procedure_gap_corroboration_request_received',[0]*10)])
        self.check('identity-procedure-gap','e3',[('measurement','identity_procedure_gap_discriminator_inventory_complete',None)])
    def test_authentication_outcomes(self):
        self.check('authentication-reject','e3',[('proc','authentication_reject_discriminator_delivery_verified',[0]*10,True)],'refuted')
        self.check('authentication-reject','e3',[('proc','authentication_reject_discriminator_security_started',[1]*10)])
        self.check('authentication-timeout','e1',[('core','authentication_timeout_observation_capture_end_ms',[250]*10)])
        self.check('authentication-timeout','e3',[('measurement','authentication_timeout_discriminator_inventory_complete',[0]*10)])
    def test_nas_security_separation(self):
        self.check('nas-security-failure','e3',[('rrc','nas_security_failure_discriminator_as_failure',[1]*10,True)],'refuted')
        self.check('nas-security-failure','e3',[('measurement','nas_security_failure_discriminator_inventory_complete',None)])
    def test_registration_outcomes_and_area(self):
        self.check('registration-reject','e3',[('service','registration_reject_discriminator_other_service_delivered',[0]*10,True)],'refuted')
        self.check('registration-no-accept','e2',[('proc','registration_no_accept_corroboration_response_sent',[0]*10)])
        self.assertEqual(self.measure('registration-area-restriction','e1','mean_area_failure_share_increase'),Fraction(14,25))
        self.check('registration-area-restriction','e1',[('core','registration_area_restriction_observation_reference_attempts',[0]*10)])
        self.check('registration-area-restriction','e3',[('budget','registration_area_restriction_discriminator_resource_capacity',[0]*10)])
    def test_applicable_backoff_and_service_request(self):
        self.assertEqual(self.measure('nas-backoff','e2','mean_remaining_applicable_wait'),160)
        self.check('nas-backoff','e2',[('conf','nas_backoff_corroboration_timer_ms',[50]*10)])
        self.check('nas-backoff','e3',[('access','nas_backoff_discriminator_uac_deferred',[1]*10,True)],'refuted')
        self.check('service-request-reject','e3',[('paths','service_request_reject_discriminator_new_pdu_session',[1]*10,True)],'refuted')
        self.check('service-request-reject','e2',[('admission','service_request_reject_corroboration_resource_capacity',[0]*10)])
if __name__=='__main__':unittest.main()
