"""FWA evidence release 92 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV092Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=92
