"""Mobility directed neighbor and preparation tests."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class PreparationMobilityTests(MobilityContract,unittest.TestCase):
    release=49
    def test_neighbor_inventory_distinct_from_policy(self):
        self.check('neighbor-missing','e2',[('topo','neighbor_missing_corroboration_relation_usable',[1]*10)])
        self.check('neighbor-excluded','e2',[('conf','neighbor_excluded_corroboration_actual_excluded',None)])
        self.check('neighbor-excluded','e3',[('conf','neighbor_excluded_discriminator_intended_permits',[0]*10,True)],'refuted')
        self.check('identity-ambiguity','e2',[('topo','identity_ambiguity_corroboration_assessed_candidates',[1]*10)])
    def test_interface_and_explicit_reject(self):
        self.check('xn-unavailable','e2',[('transport','xn_unavailable_corroboration_transport_reachable',[1]*10,True)],'refuted')
        self.check('xn-prep-reject','e1',[('proc','xn_prep_reject_observation_unresolved',[1]*10)])
        self.check('xn-prep-reject','e3',[('rach','xn_prep_reject_discriminator_access_count',[1]*10)])
        self.check('ng-prep-reject','e3',[('core','ng_prep_reject_'+part+'_core_response_seen',[0]*10,True) for part in ('corroboration','discriminator')],'refuted')
    def test_admission_and_context(self):
        self.assertEqual(self.measure('target-admission','e1','mean_rejection_share_increase'),Fraction(12,25))
        self.check('target-admission','e2',[('budget','target_admission_corroboration_target_utilization',[.2]*10,True)],'refuted')
        self.check('context-incompatibility','e1',[('cap','context_incompatibility_observation_compatible_attempts',[1]*10)])
        self.check('context-incompatibility','e3',[('paths','context_incompatibility_discriminator_path_available',None)])
    def test_timeout_and_asymmetry(self):
        self.assertEqual(self.measure('preparation-timeout','e2','mean_target_processing_duration'),176)
        self.check('preparation-timeout','e1',[('proc','preparation_timeout_observation_capture_end_ms',[150]*10)])
        self.check('preparation-timeout','e3',[('measurement','preparation_timeout_discriminator_transaction_complete',[0]*10)])
        self.assertEqual(self.measure('relation-asymmetry','e1','mean_directed_failure_share_excess'),Fraction(12,25))
        self.check('relation-asymmetry','e3',[('budget','relation_asymmetry_discriminator_reverse_load',[.9]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
