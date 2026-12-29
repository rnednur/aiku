"""Transport/core evidence release 83 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV083Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=83
