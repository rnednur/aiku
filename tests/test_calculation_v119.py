"""Site energy evidence release 119 contract tests."""
import unittest
from site_energy_contract_helpers import SiteEnergyContract, HistoricalSiteEnergyContract

class CalculationV119Tests(SiteEnergyContract, HistoricalSiteEnergyContract, unittest.TestCase):
    release=119
