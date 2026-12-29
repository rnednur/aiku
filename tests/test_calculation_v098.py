"""FWA evidence release 98 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV098Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=98
