"""Investigation evidence release 122 contract tests."""
import unittest
from investigation_contract_helpers import InvestigationContract, HistoricalInvestigationContract

class CalculationV122Tests(InvestigationContract, HistoricalInvestigationContract, unittest.TestCase):
    release=122
