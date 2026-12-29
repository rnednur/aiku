"""Temporal evidence release 114 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV114Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=114
