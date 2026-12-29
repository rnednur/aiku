"""Transport/core evidence release 81 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV081Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=81
