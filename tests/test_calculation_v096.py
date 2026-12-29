"""FWA evidence release 96 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV096Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=96
