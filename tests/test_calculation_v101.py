"""Geospatial evidence release 101 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV101Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=101
