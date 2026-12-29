"""NR multi-connectivity evidence release 87 contract tests."""
import unittest
from mc_contract_helpers import MCContract, HistoricalSCGContract

class CalculationV087Tests(MCContract, HistoricalSCGContract, unittest.TestCase):
    release=87
