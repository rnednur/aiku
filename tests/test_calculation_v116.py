"""Site energy evidence release 116 contract tests."""
import unittest
from site_energy_contract_helpers import SiteEnergyContract, HistoricalSiteEnergyContract

class CalculationV116Tests(SiteEnergyContract, HistoricalSiteEnergyContract, unittest.TestCase):
    release=116
