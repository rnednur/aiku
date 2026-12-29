import unittest
from fractions import Fraction
from qos_contract_helpers import QosContract
class ClassQosTests(QosContract,unittest.TestCase):
    release=67
    def test_class_profile_and_scope(self):
        self.assertEqual(self.measure('class-label-mix','e1','mean_class_mismatch_share'),Fraction(14,25))
        self.check('class-label-mix','e1',[('qclass','class_label_mix_observation_unresolved',[1]*10)])
        self.assertEqual(self.measure('class-label-mix','symptom','service_adverse_share_change'),0)
        self.check('custom-5qi-profile','e2',[('qclass','custom_5qi_profile_corroboration_actual_known',[0]*10)])
        self.check('qfi-scope','e1',[('paths','qfi_scope_observation_identity_matched',[0]*10)])
        self.check('qfi-scope','e3',[('core','qfi_scope_discriminator_transition',[1]*10,True)],'refuted')
    def test_mapping_and_attribution(self):
        self.check('sdap-mapping-gap','e2',[('rrc','sdap_mapping_gap_corroboration_mapping_verified',[0]*10)])
        self.assertEqual(self.measure('drb-aggregation','e1','mean_unattributed_tb_share'),Fraction(14,25))
        self.check('drb-aggregation','e1',[('qclass','drb_aggregation_observation_unattributed_tb',[11]*10)])
        self.check('eps-default-bearer','e3',[('measurement','eps_default_bearer_discriminator_classification_verified',[0]*10)])
        self.check('qos-rule-mismatch','e2',[('core','qos_rule_mismatch_corroboration_precedence_verified',[0]*10)])
    def test_treatment_and_admission(self):
        self.check('interworking-class-map','e3',[('mob','interworking_class_map_discriminator_new_session',[1]*10,True)],'refuted')
        self.check('class-treatment-mismatch','e2',[('conf','class_treatment_mismatch_corroboration_policy_verified',[0]*10)])
        self.assertEqual(self.measure('gbr-admission-reject','e1','mean_explicit_rejection_share'),Fraction(14,25))
        self.check('gbr-admission-reject','e1',[('admission','gbr_admission_reject_observation_unresolved',[1]*10)])
if __name__=='__main__':unittest.main()
