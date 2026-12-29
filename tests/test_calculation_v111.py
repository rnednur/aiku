"""Temporal evidence release 111 contract tests."""
import unittest
from temporal_contract_helpers import TemporalContract, HistoricalTemporalContract

class CalculationV111Tests(TemporalContract, HistoricalTemporalContract, unittest.TestCase):
    release=111
