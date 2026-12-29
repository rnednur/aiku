"""Transport/core evidence release 80 contract tests."""
import unittest
from path_contract_helpers import PathContract, HistoricalPathContract

class CalculationV080Tests(PathContract, HistoricalPathContract, unittest.TestCase):
    release=80
