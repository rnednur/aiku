"""FWA evidence release 99 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV099Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=99
