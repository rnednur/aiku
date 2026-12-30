"""Site energy evidence release 118 contract tests."""
import unittest
from site_energy_contract_helpers import SiteEnergyContract, HistoricalSiteEnergyContract

class CalculationV118Tests(SiteEnergyContract, HistoricalSiteEnergyContract, unittest.TestCase):
    release=118
