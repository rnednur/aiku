"""Offline arithmetic for already-qualified synthetic aggregate facts.

This is intentionally separate from evidence assertion derivation. A ratio
does not set a flag, establish meter topology, validate data or grant access.
"""
from decimal import Decimal, localcontext
from datetime import datetime
from .core import PackError, validate_data


def _time(value):
    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00').replace('z', '+00:00'))
    except ValueError as exc:
        raise PackError('Invalid accounting timestamp') from exc


def calculate_energy_accounting(data):
    validate_data(data, 'energy-accounting')
    start, end = _time(data['window_start']), _time(data['window_end'])
    if end <= start:
        raise PackError('Accounting interval must have positive duration')
    quality = {}
    amounts = {}
    specs = {
        'energy': ('kwh', 'nonoverlapping_boundary'),
        'delivery': ('bytes', 'unique_delivered'),
        'population': ('active_users', 'window_distinct'),
    }
    for name, (amount_key, qualification) in specs.items():
        row = data.get(name)
        if row is None:
            quality[name] = 'missing'
            continue
        if (row['boundary_token'] != data['boundary_token']
                or _time(row['window_start']) != start
                or _time(row['window_end']) != end
                or (name != 'energy' and row['service_scope_token'] != data['service_scope_token'])):
            quality[name] = 'scope_mismatch'
            continue
        if row['complete'] is not True or row[qualification] is not True:
            quality[name] = 'unqualified'
            continue
        amounts[name] = Decimal(str(row[amount_key]))
        quality[name] = 'qualified_input'

    def ratio(top, bottom, unit, multiplier=Decimal(1), denominator_scale=Decimal(1)):
        if top not in amounts or bottom not in amounts:
            return {'value': None, 'unit': unit, 'state': 'unknown',
                    'reason': 'missing, mismatched or unqualified input'}
        if amounts[bottom] == 0:
            return {'value': None, 'unit': unit, 'state': 'unknown',
                    'reason': 'zero denominator'}
        # Decimal-string output avoids float overflow and silent loss of
        # integer precision. 28 significant digits, not measurement accuracy.
        with localcontext() as ctx:
            ctx.prec = 28
            result = amounts[top] * multiplier / (amounts[bottom] * denominator_scale)
        return {'value': str(result), 'unit': unit, 'state': 'computed',
                'reason': 'arithmetic from supplied synthetic aggregates'}

    return {
        'mode': 'synthetic_offline_arithmetic',
        'boundary_token': data['boundary_token'],
        'service_scope_token': data['service_scope_token'],
        'window_start': data['window_start'],
        'window_end': data['window_end'],
        'input_status': quality,
        'energy_per_gb': ratio('energy', 'delivery', 'kWh/GB', Decimal(10)**9),
        'energy_per_active_user': ratio('energy', 'population', 'kWh/window-distinct-active-user'),
        'data_energy_efficiency': ratio('delivery', 'energy', 'bit/J', Decimal(8), Decimal(3600000)),
        'evidence_assertions_derived': False,
        'collection_authorized': False,
        'execution_authorized': False,
        'note': 'GB is decimal 10^9 bytes. Input attestations and provenance are external; no threshold, diagnosis, causal saving, financial outcome or production readiness is established.',
    }
