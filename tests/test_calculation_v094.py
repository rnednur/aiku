"""FWA evidence release 94 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV094Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=94
