"""FWA evidence release 93 contract tests."""
import unittest
from fwa_contract_helpers import FWAContract, HistoricalFWAContract

class CalculationV093Tests(FWAContract, HistoricalFWAContract, unittest.TestCase):
    release=93
