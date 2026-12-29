import unittest
from voice_contract_helpers import VoiceContract,StreamContract
class VoiceV076Tests(VoiceContract,StreamContract,unittest.TestCase):
    release=76
if __name__=='__main__':unittest.main()
