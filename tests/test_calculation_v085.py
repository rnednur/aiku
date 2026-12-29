"""Transport/core evidence release 85 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV085Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=85
