"""NR multi-connectivity evidence release 90 contract tests."""
import unittest
from mc_contract_helpers import MCContract, HistoricalSCGContract

class CalculationV090Tests(MCContract, HistoricalSCGContract, unittest.TestCase):
    release=90
