"""Site energy evidence release 117 contract tests."""
import unittest
from site_energy_contract_helpers import SiteEnergyContract, HistoricalSiteEnergyContract

class CalculationV117Tests(SiteEnergyContract, HistoricalSiteEnergyContract, unittest.TestCase):
    release=117
