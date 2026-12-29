"""Temporal evidence release 112 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV112Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=112
