import unittest
from fractions import Fraction
from qos_contract_helpers import QosContract
class RateQosTests(QosContract,unittest.TestCase):
    release=68
    def test_guarantees_and_caps(self):
        self.assertEqual(self.measure('gbr-rate-shortfall','e1','mean_delivery_rate'),520000)
        self.check('gbr-rate-shortfall','e1',[('rate','gbr_rate_shortfall_observation_active_seconds',[0]*10)])
        self.check('gbr-rate-shortfall','e2',[('hproc','gbr_rate_shortfall_corroboration_radio_bytes',[1]*10)])
        self.check('rate-cap-enforcement','e2',[('queue','rate_cap_enforcement_corroboration_final',[0]*10)])
        self.check('aggregate-rate-cap','e3',[('measurement','aggregate_rate_cap_discriminator_overlap',[1]*10,True)],'refuted')
    def test_admission_burst_and_accounting(self):
        self.check('arp-preemption','e3',[('sched','arp_preemption_discriminator_scheduler_inferred',[1]*10,True)],'refuted')
        self.check('policy-activation-gap','e2',[('proc','policy_activation_gap_corroboration_decision_verified',[0]*10)])
        self.check('delay-critical-burst','e1',[('pkt','delay_critical_burst_observation_unknown',[1]*10)])
        self.check('gbr-averaging-window','e2',[('rate','gbr_averaging_window_corroboration_independent_bytes',[0]*10)])
        self.check('queue-backlog','e1',[('queue','queue_backlog_observation_end_queue',[0]*10)])
        self.check('priority-inversion','e2',[('sched','priority_inversion_corroboration_high_grants',[11]*10)])
if __name__=='__main__':unittest.main()
