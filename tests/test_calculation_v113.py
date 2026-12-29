"""Temporal evidence release 113 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV113Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=113
