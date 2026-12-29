"""Temporal evidence release 109 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV109Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=109
