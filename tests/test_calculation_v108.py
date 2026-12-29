"""Temporal evidence release 108 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV108Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=108
