"""FWA evidence release 95 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV095Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=95
