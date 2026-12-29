"""Temporal evidence release 115 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV115Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=115
