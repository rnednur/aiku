"""Mobility measurement reporting and decision tests."""
import unittest
from fractions import Fraction
from mobility_contract_helpers import MobilityContract
class MeasurementMobilityTests(MobilityContract,unittest.TestCase):
    release=48
    def test_actual_a3_a5_reconstruction(self):
        self.assertEqual(self.measure('a3-offset','e2','mean_effective_event_margin'),Fraction(-23,5))
        self.check('a3-offset','e2',[('conf','a3_offset_corroboration_event_offset',[0]*10)])
        self.check('a5-threshold','e2',[('conf','a5_threshold_corroboration_threshold2',None)])
        self.check('a5-threshold','e3',[('mevent','a5_threshold_discriminator_observed',[3]*10)])
    def test_timing_filter_and_capture(self):
        self.check('ttt-delay','e1',[('mevent','ttt_delay_observation_reset_ms',[50]*10)])
        self.check('filter-lag','e2',[('mevent','filter_lag_corroboration_filtered_current',None)])
        self.check('filter-lag','e3',[('sync','filter_lag_discriminator_clock_uncertainty_ms',[6]*10)])
        self.check('hysteresis-instability','e2',[('mevent','hysteresis_instability_corroboration_transition_count',[2]*10)])
    def test_gap_object_and_quantity(self):
        self.check('measurement-gap','e2',[('conf','measurement_gap_corroboration_configured_gap',[0]*10)])
        self.check('measurement-object','e2',[('conf','measurement_object_corroboration_actual_object',None)])
        self.check('quantity-mismatch','e2',[('measurement','quantity_mismatch_corroboration_analysis_quantity','synthetic-ssb',True)],'refuted')
    def test_report_absence_and_decision_time(self):
        self.check('report-delivery','e1',[('proc','report_delivery_observation_capture_end_ms',[100]*10)])
        self.check('report-delivery','e3',[('ctrl','report_delivery_discriminator_received',None)])
        self.assertEqual(self.measure('decision-delay','e1','mean_decision_delay'),132)
        self.check('decision-delay','e2',[('proc','decision_delay_corroboration_response_ms',[0]*10)])
if __name__=='__main__':unittest.main()
