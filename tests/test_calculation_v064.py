import unittest
from fractions import Fraction
from harq_contract_helpers import HarqContract
class TimingHarqTests(HarqContract,unittest.TestCase):
    release=64
    def test_delay_and_process(self):
        self.assertEqual(self.measure('harq-rtt-delay','e1','mean_attempt_interval'),164)
        self.check('harq-rtt-delay','e2',[('hfb','harq_rtt_delay_corroboration_feedback_ms',[400]*10)])
        self.assertEqual(self.measure('harq-process-pressure','e1','mean_process_occupancy'),Fraction(22,25))
        self.check('harq-process-pressure','e1',[('hproc','harq_process_pressure_observation_free',[1]*10)])
        self.check('tdd-opportunity','e2',[('conf','tdd_opportunity_corroboration_timing_verified',[0]*10)])
    def test_context_reconciliation(self):
        self.assertEqual(self.measure('drx-context','e1','mean_inactive_occasion_share'),Fraction(12,25))
        self.assertEqual(self.measure('drx-context','symptom','service_adverse_share_change'),0)
        self.check('drx-context','e2',[('conf','drx_context_corroboration_timer_context',[0]*10)])
        self.assertEqual(self.measure('bwp-context','e2','mean_reconciled_event_share'),Fraction(12,25))
        self.check('bwp-context','e3',[('sync','bwp_context_discriminator_clock_matched',[0]*10)])
        self.check('recovery-priority','e3',[('qos','recovery_priority_discriminator_policy_matched',[0]*10,True)],'refuted')
    def test_rlc_timeline_and_segments(self):
        self.check('rlc-am-recovery','e2',[('rlc','rlc_am_recovery_corroboration_status_seq',[11]*10,True)],'refuted')
        self.assertEqual(self.measure('rlc-status-delay','e1','mean_status_wait'),114)
        self.check('rlc-status-delay','e1',[('rlc','rlc_status_delay_observation_status_ms',[50]*10)])
        self.assertEqual(self.measure('rlc-segment-gap','e1','mean_missing_segment_share'),Fraction(2,5))
        self.check('rlc-segment-gap','e1',[('rlc','rlc_segment_gap_observation_missing_segments',[5]*10)])
        self.check('rlc-reassembly-gap','e3',[('pdcp','rlc_reassembly_gap_discriminator_pdcp_wait',[1]*10,True)],'refuted')
if __name__=='__main__':unittest.main()
