"""Geospatial evidence release 102 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV102Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=102
