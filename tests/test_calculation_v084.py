"""Transport/core evidence release 84 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV084Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=84
