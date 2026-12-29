import unittest
from voice_contract_helpers import VoiceContract,StreamContract
class VoiceV075Tests(VoiceContract,StreamContract,unittest.TestCase):
    release=75
if __name__=='__main__':unittest.main()
