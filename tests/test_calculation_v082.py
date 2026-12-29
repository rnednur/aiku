"""Transport/core evidence release 82 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV082Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=82
