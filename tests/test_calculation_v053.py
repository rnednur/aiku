"""Complete mobility registry and qualified trajectory, steering and evidence-quality tests."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class CompleteMobilityTests(MobilityContract,unittest.TestCase):
    release=53
    def test_complete_catalog(self):
        required={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(set(self.R.family['target_map']),required)
        self.assertEqual(len(self.R.slugs),60)
        self.assertEqual(len(self.R.calculators),181)
    def test_trajectory_and_overlap(self):
        self.assertEqual(self.measure('fast-mobility','e1','mean_speed'),30)
        self.check('fast-mobility','e1',[('spatial','fast_mobility_observation_elapsed_ms',[0]*10)])
        self.check('corner-transition','e2',[('rf','corner_transition_corroboration_exit_ms',[50]*10),('rf','corner_transition_corroboration_enter_ms',[100]*10)])
        self.check('corridor-transition','e3',[('survey','corridor_transition_discriminator_independent_passes',[11]*10)])
    def test_steering_accounting(self):
        self.assertEqual(self.measure('load-steering-rejected','e2','mean_target_occupancy'),Fraction(9,10))
        self.check('load-steering-rejected','e1',[('proc','load_steering_rejected_observation_unresolved',[1]*10)])
        self.assertEqual(self.measure('load-steering-ineffective','e1','mean_source_load_relief'),Fraction(2,25))
        self.check('load-steering-ineffective','e2',[('flow','load_steering_ineffective_corroboration_transfer_delivered',[9]*10)])
    def test_model_and_denominator(self):
        self.assertEqual(self.measure('boundary-residual','e1','mean_signed_boundary_residual'),Fraction(14,25))
        self.check('boundary-residual','e3',[('model','boundary_residual_discriminator_calibrated',[0]*10,True)],'refuted')
        self.assertEqual(self.measure('denominator-mismatch','e2','mean_denominator_difference'),4)
        self.check('denominator-mismatch','e2',[('measurement','denominator_mismatch_corroboration_raw_counts_complete',[0]*10)])
    def test_trace_censoring_and_pair_exposure(self):
        self.assertEqual(self.measure('trace-censoring','e1','mean_missing_outcome_share'),Fraction(14,25))
        self.check('trace-censoring','e2',[('measurement','trace_censoring_corroboration_independent_gaps',[11]*10)])
        self.check('trace-censoring','e3',[('service','trace_censoring_discriminator_service_expected',None)])
        self.check('pair-concentration','e2',[('proc','pair_concentration_corroboration_stage_failures',[9]*10)])
        self.check('pair-concentration','e3',[('topo','pair_concentration_discriminator_other_sources_matched',[0]*10,True)],'refuted')
    def test_regression_control(self):
        self.assertEqual(self.measure('mobility-regression','e2','mean_adjusted_failure_regression'),Fraction(14,25))
        self.check('mobility-regression','e1',[('proc','mobility_regression_observation_after_start_ms',[100]*10)])
        self.check('mobility-regression','e2',[('mob','mobility_regression_corroboration_control_failures',[11]*10)])
        self.check('mobility-regression','e3',[('measurement','mobility_regression_discriminator_control_failures',[8]*8+[1]*2,True)],'refuted')
if __name__=='__main__':unittest.main()
