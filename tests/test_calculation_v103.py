"""Geospatial evidence release 103 contract tests."""
import unittest
from geo_contract_helpers import GeoContract, HistoricalGeoContract

class CalculationV103Tests(GeoContract, HistoricalGeoContract, unittest.TestCase):
    release=103
