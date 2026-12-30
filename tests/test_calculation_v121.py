"""Investigation evidence release 121 contract tests."""
import unittest
from investigation_contract_helpers import InvestigationContract, HistoricalInvestigationContract

class CalculationV121Tests(InvestigationContract, HistoricalInvestigationContract, unittest.TestCase):
    release=121
