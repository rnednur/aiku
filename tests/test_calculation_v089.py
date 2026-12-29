"""NR multi-connectivity evidence release 89 contract tests."""
import unittest
from mc_contract_helpers import MCContract, HistoricalSCGContract

class CalculationV089Tests(MCContract, HistoricalSCGContract, unittest.TestCase):
    release=89
