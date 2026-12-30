"""Investigation evidence release 123 contract tests."""
import unittest
from investigation_contract_helpers import InvestigationContract, HistoricalInvestigationContract

class CalculationV123Tests(InvestigationContract, HistoricalInvestigationContract, unittest.TestCase):
    release=123
