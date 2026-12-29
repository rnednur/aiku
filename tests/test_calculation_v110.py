"""Temporal evidence release 110 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV110Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=110
