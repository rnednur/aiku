import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class CompleteHarqTests(HarqContract,unittest.TestCase):
    release=66
    def test_complete_catalog(self):
        required={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(set(self.R.family['target_map']),required)
        self.assertEqual(len(self.R.slugs),56)
        self.assertEqual(len(self.R.calculators),169)
    def test_chronic_and_qos(self):
        self.assertEqual(self.measure('chronic-cluster','e1','mean_adverse_window_share'),Fraction(33,50))
        self.check('chronic-cluster','e1',[('hproc','chronic_cluster_observation_observed_windows',[9]*10)])
        self.check('chronic-cluster','e2',[('rf','chronic_cluster_corroboration_independent_windows',[11]*10)])
        self.check('chronic-cluster','e3',[('survey','chronic_cluster_discriminator_selection_qualified',[0]*10,True)],'refuted')
        self.assertEqual(self.measure('qos-mix','e1','mean_qos_failure_rate_difference'),Fraction(14,25))
        self.check('qos-mix','e1',[('hproc','qos_mix_observation_unknown_attribution',[1]*10)])
        self.check('qos-mix','e3',[('qos','qos_mix_discriminator_mixed_tb_unknown',[1]*10,True)],'refuted')
    def test_exact_reweighting_and_denominators(self):
        self.assertEqual(self.measure('mix-normalization','e1','mean_raw_rate_shift'),Fraction(48,125))
        self.assertEqual(self.measure('mix-normalization','e2','mean_standardized_rate_shift'),0)
        self.check('mix-normalization','e2',[('harq','mix_normalization_corroboration_ref_first_total',[0]*10)])
        self.assertEqual(self.measure('initial-rate-denominator','e1','mean_reported_minus_qualified_rate'),Fraction(98,275))
        self.assertEqual(self.measure('initial-rate-denominator','e1','mean_first_unknown_share'),Fraction(2,15))
        self.assertEqual(self.measure('initial-rate-denominator','e2','mean_reconstructed_initial_failure'),Fraction(1,10))
        self.assertEqual(self.measure('initial-rate-denominator','symptom','service_adverse_share_change'),0)
        self.check('initial-rate-denominator','e1',[('measurement','initial_rate_denominator_observation_reported_failed',[13]*10)])
        self.check('initial-rate-denominator','e2',[('measurement','initial_rate_denominator_corroboration_independent_unknown',[0]*10)])
        self.check('initial-rate-denominator','e3',[('harq','initial_rate_denominator_discriminator_reference_failed',[8]*10,True)],'refuted')
    def test_partial_trace_and_forecast(self):
        self.assertEqual(self.measure('trace-process-alignment','e1','mean_unobserved_or_unjoined_share'),Fraction(12,25))
        self.assertEqual(self.measure('trace-process-alignment','symptom','service_adverse_share_change'),0)
        self.check('trace-process-alignment','e2',[('measurement','trace_process_alignment_corroboration_independent_missing',[3]*10)])
        self.check('trace-process-alignment','e3',[('measurement','trace_process_alignment_discriminator_authorized_scope',[0]*10)])
        self.assertEqual(self.measure('predicted-rf-residual','e1','mean_prediction_residual'),Fraction(14,25))
        self.check('predicted-rf-residual','e1',[('model','predicted_rf_residual_observation_lower',[.3]*10)])
        self.check('predicted-rf-residual','e2',[('model','predicted_rf_residual_corroboration_heldout',[0]*10)])
        self.check('predicted-rf-residual','e3',[('model','predicted_rf_residual_discriminator_extrapolation',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
