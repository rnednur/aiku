"""Geospatial evidence release 106 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV106Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=106
