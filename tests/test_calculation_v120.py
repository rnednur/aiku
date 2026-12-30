"""Site energy evidence release 120 contract tests."""
import unittest
from site_energy_contract_helpers import SiteEnergyContract, HistoricalSiteEnergyContract

class CalculationV120Tests(SiteEnergyContract, HistoricalSiteEnergyContract, unittest.TestCase):
    release=120
