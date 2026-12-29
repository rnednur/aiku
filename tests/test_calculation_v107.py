"""Geospatial evidence release 107 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV107Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=107
