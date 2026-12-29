"""Geospatial evidence release 105 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV105Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=105
