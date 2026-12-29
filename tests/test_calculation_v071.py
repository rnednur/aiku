import unittest
from fractions import Fraction
from qos_contract_helpers import QosContract
class CohortQosTests(QosContract,unittest.TestCase):
    release=71
    def test_timing_and_loss(self):
        self.check('upf-packet-discard','e2',[('flow','upf_packet_discard_corroboration_independent_drop',[0]*10)])
        self.check('rtt-oneway-confusion','e2',[('sync','rtt_oneway_confusion_corroboration_clock_error_ms',[100]*10)])
        self.check('clock-alignment-gap','e2',[('sync','clock_alignment_gap_corroboration_alignment_verified',[0]*10)])
        self.check('delay-variation','e3',[('media','delay_variation_discriminator_rtp_conflated',[1]*10,True)],'refuted')
    def test_class_cohorts_and_mix(self):
        self.assertEqual(self.manifest['qci-voice-cohort']['technology'],'LTE')
        self.assertEqual(self.manifest['qci-data-cohort']['technology'],'LTE')
        self.check('qci-voice-cohort','e3',[('demand','qci_voice_cohort_discriminator_silent',[1]*10,True)],'refuted')
        self.check('qci-data-cohort','e1',[('qclass','qci_data_cohort_observation_qci',[1]*10)])
        self.check('delay-critical-service-gap','e2',[('flow','delay_critical_service_gap_corroboration_unique_delivered',[0]*10)])
        self.check('class-geographic-gap','e3',[('survey','class_geographic_gap_discriminator_sampling_bias',[1]*10,True)],'refuted')
        self.assertEqual(self.measure('class-mix-shift','e2','mean_standardized_delta'),0)
        self.assertEqual(self.measure('class-mix-shift','e2','mean_raw_delta'),Fraction(32,125))
        self.check('class-denominator','e2',[('measurement','class_denominator_corroboration_independent_den',[0]*10)])
if __name__=='__main__':unittest.main()
