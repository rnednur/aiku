"""Geospatial evidence release 100 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV100Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=100
