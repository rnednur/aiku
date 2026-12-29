"""Geospatial evidence release 104 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV104Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=104
