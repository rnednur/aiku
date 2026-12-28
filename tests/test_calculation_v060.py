"""Matched change comparisons and independently reconciled observation censoring."""
import unittest
from fractions import Fraction
from reliability_contract_helpers import ReliabilityContract

class FinalReliabilityTests(ReliabilityContract,unittest.TestCase):
    release=60
    def test_complete_catalog(self):
        required={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(set(self.R.family['target_map']),required)
        self.assertEqual(len(self.R.slugs),62)
        self.assertEqual(len(self.R.calculators),187)
    def test_control_adjusted_change(self):
        s='regression-change'
        self.assertEqual(self.measure(s,'e1','mean_treated_failure_increase'),Fraction(14,25))
        self.assertEqual(self.measure(s,'e1','mean_control_failure_increase'),Fraction(2,25))
        self.assertEqual(self.measure(s,'e1','mean_control_adjusted_failure_increase'),Fraction(12,25))
        self.assertEqual(self.measure(s,'e2','mean_control_adjusted_procedure_failure_increase'),Fraction(2,5))
        self.check(s,'e1',[('service','regression_change_observation_control_post_failed',[8]*10,True)],'refuted')
        self.check(s,'e1',[('service','regression_change_observation_post_failed',[11]*10)])
        self.check(s,'e1',[('service','regression_change_observation_control_pre_eligible',[0]*10)])
    def test_temporal_scope_and_control(self):
        s='regression-change'
        self.check(s,'e1',[('conf','regression_change_observation_effective_ms',[350]*10)])
        self.check(s,'e1',[('conf','regression_change_observation_post_end_ms',[450]*10)])
        self.check(s,'e1',[('availability','regression_change_observation_control_unchanged',[0]*10)])
        self.check(s,'e1',[('conf','regression_change_observation_effective_scope_matched',None)])
        self.check(s,'e2',[('budget','regression_change_corroboration_control_resource_exposed',[1]*10,True)],'refuted')
        self.check(s,'e2',[('proc','regression_change_corroboration_affected_post_failed',[11]*10)])
    def test_competing_events_and_definition(self):
        s='regression-change'
        for code,field,value in [('availability','concurrent_outage',1),('conf','competing_change',1),('conf','planned_work',1),('demand','exposure_matched',0),('measurement','season_matched',0),('measurement','definition_matched',0),('measurement','pretrend_compatible',0)]:
            self.check(s,'e3',[(code,'regression_change_discriminator_'+field,[value]*10,True)],'refuted')
        self.check(s,'e3',[('measurement','regression_change_discriminator_history_complete',[0]*10)])
    def test_missing_not_service_failure(self):
        s='trace-censoring'
        self.assertEqual(self.measure(s,'symptom','service_adverse_share_change'),0)
        self.assertEqual(self.measure(s,'e1','mean_missing_endpoint_share'),Fraction(12,25))
        self.assertEqual(self.measure(s,'e1','mean_apparent_failure_excess'),Fraction(12,25))
        self.assertEqual(self.measure(s,'e1','mean_observed_failure_lower_bound'),Fraction(1,10))
        self.assertEqual(self.measure(s,'e3','mean_independent_failure_increase'),0)
        self.check(s,'e1',[('service','trace_censoring_observation_apparent_failed',[9]*10)])
        self.check(s,'e1',[('measurement','trace_censoring_observation_reference_complete',[0]*10)])
        self.check(s,'e1',[('measurement','trace_censoring_observation_missing',None)])
    def test_capture_and_independent_service(self):
        s='trace-censoring'
        self.assertEqual(self.measure(s,'e2','mean_unobserved_endpoint_share'),Fraction(12,25))
        self.check(s,'e2',[('measurement','trace_censoring_corroboration_independent_missing',[5]*10)])
        self.check(s,'e2',[('sync','trace_censoring_corroboration_clock_checked',[0]*10)])
        self.check(s,'e2',[('measurement','trace_censoring_corroboration_joined_endpoints',[5]*10)])
        self.check(s,'e3',[('measurement','trace_censoring_discriminator_independent_complete',[0]*10)])
        self.check(s,'e3',[('service','trace_censoring_discriminator_actual_service_loss',[1]*10,True)],'refuted')
        self.check(s,'e3',[('service','trace_censoring_discriminator_independent_failed',[8]*10,True),
                            ('service','trace_censoring_discriminator_independent_succeeded',[2]*10,True)],'refuted')
        self.check(s,'e3',[('service','trace_censoring_discriminator_independent_eligible',[0]*10)])
if __name__=='__main__':unittest.main()
