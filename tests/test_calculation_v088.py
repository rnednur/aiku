"""NR multi-connectivity evidence release 88 contract tests."""
import unittest
from mc_contract_helpers import MCContract, HistoricalSCGContract

class CalculationV088Tests(MCContract, HistoricalSCGContract, unittest.TestCase):
    release=88
