"""NR multi-connectivity evidence release 91 contract tests."""
import unittest
from mc_contract_helpers import MCContract, HistoricalSCGContract

class CalculationV091Tests(MCContract, HistoricalSCGContract, unittest.TestCase):
    release=91
