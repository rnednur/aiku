"""FWA evidence release 97 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV097Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=97
